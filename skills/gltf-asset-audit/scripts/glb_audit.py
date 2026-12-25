# -*- coding: utf-8 -*-
"""glb_audit.py — GLB/VRM 资产体检（纯 numpy，无头）：面数/拓扑/材质/贴图/骨/权重/VRM/预算。
用法: python glb_audit.py <file.glb> [--json out.json] [--budget pc|mobile|vrchat|none]
"""
import sys, json, struct
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
BUDGETS = {'none': None, 'pc': 50000, 'mobile': 5000, 'vrchat': 32000}


def load_glb(path):
    data = open(path, 'rb').read()
    magic, ver, length = struct.unpack_from('<4sII', data, 0)
    if magic != b'glTF': raise SystemExit('not a glb')
    off = 12; js = None; binc = b''
    while off < length:
        clen, ctype = struct.unpack_from('<II', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A: js = json.loads(chunk.decode('utf-8'))
        elif ctype == 0x004E4942: binc = chunk
        off += 8 + clen + ((4 - clen % 4) % 4 if clen % 4 else 0)
    return js, binc


def acc(js, binc, idx):
    a = js['accessors'][idx]; bv = js['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]; count = a['count']
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride', 0); isz = dt.itemsize * n
    if stride and stride != isz:
        raw = np.frombuffer(binc, dtype=np.uint8, count=stride * count, offset=start).reshape(count, stride)[:, :isz].copy()
        return raw.view(dt).reshape(count, n)
    return np.frombuffer(binc, dtype=dt, count=count * n, offset=start).reshape(count, n)


def img_size(b):
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: i += 1; continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                return struct.unpack('>HH', b[i + 5:i + 9])[::-1]
            if m in (0xD8, 0xD9) or 0xD0 <= m <= 0xD7: i += 2; continue
            ln = struct.unpack('>H', b[i + 2:i + 4])[0]; i += 2 + ln
    return None


def audit(path, budget='none'):
    js, binc = load_glb(path)
    res = dict(file=path, size_mb=round(len(open(path, 'rb').read()) / 1048576, 2))
    tris = 0; verts = 0; prims = 0; ng = 0
    all_tri = []; vbase = 0
    lo = np.array([1e9] * 3); hi = -lo
    maxinf = 0; unweighted = 0; badsum = 0
    for mi, m in enumerate(js.get('meshes', [])):
        for p in m.get('primitives', []):
            prims += 1
            pa = p['attributes']
            pos = acc(js, binc, pa['POSITION']).astype(np.float32)
            verts += len(pos); lo = np.minimum(lo, pos.min(0)); hi = np.maximum(hi, pos.max(0))
            if p.get('mode', 4) == 4:
                idx = acc(js, binc, p['indices']).reshape(-1).astype(np.int64) if 'indices' in p else np.arange(len(pos), dtype=np.int64)
                t = len(idx) // 3
                if t:
                    tri = idx[:t * 3].reshape(-1, 3); tris += t
                    all_tri.append(tri + vbase)
            if 'JOINTS_0' in pa and 'WEIGHTS_0' in pa:
                w = acc(js, binc, pa['WEIGHTS_0'])
                ct = js['accessors'][pa['WEIGHTS_0']]['componentType']
                if ct == 5121: w = w.astype(np.float32) / 255.0
                elif ct == 5123: w = w.astype(np.float32) / 65535.0
                w = w.astype(np.float32)
                nz = (w > 1e-4).sum(1)
                if nz.size:
                    maxinf = max(maxinf, int(nz.max()))
                unweighted += int((nz == 0).sum())
                s = w.sum(1)
                badsum += int(((s > 1e-4) & (np.abs(s - 1.0) > 0.02)).sum())
            vbase += len(pos)
    comps = 0; open_e = 0; nm_e = 0
    if all_tri:
        tri = np.concatenate(all_tri, 0)
        parent = np.arange(vbase)
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        for a, b, c in tri:
            ra, rb, rc = find(int(a)), find(int(b)), find(int(c))
            if rb != ra: parent[rb] = ra
            if rc != ra: parent[rc] = ra
        used = np.unique(tri)
        comps = len({find(int(v)) for v in used})
        e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 0)
        e = np.sort(e, axis=1)
        _, cnt = np.unique(e, axis=0, return_counts=True)
        open_e = int((cnt == 1).sum()); nm_e = int((cnt > 2).sum())
    skins = js.get('skins', [])
    ext = js.get('extensionsUsed', []) or []
    vrm = None
    if 'VRMC_vrm' in ext:
        hb = (js.get('extensions', {}).get('VRMC_vrm', {}) or {}).get('humanoid', {}).get('humanBones', {})
        vrm = dict(kind='VRM1 (VRMC_vrm)', humanoid_bones=len(hb),
                   expressions=len((js.get('extensions', {}).get('VRMC_vrm', {}) or {}).get('expressions', {}).get('preset', {})))
    elif 'VRM' in ext:
        hb = (js.get('extensions', {}).get('VRM', {}) or {}).get('humanoid', {}).get('humanBones', [])
        vrm = dict(kind='VRM0', humanoid_bones=len(hb), expressions=len((js.get('extensions', {}).get('VRM', {}) or {}).get('blendShapeMaster', {}).get('blendShapeGroups', [])))
    # 贴图尺寸
    imgs = []
    for im in js.get('images', []):
        nm = im.get('mimeType', '')
        if 'bufferView' in im:
            bv = js['bufferViews'][im['bufferView']]
            raw = binc[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv.get('byteLength', 0)]
            sz = img_size(raw) if raw else None
            imgs.append(dict(name=im.get('name', ''), mime=nm, size=sz))
        else:
            imgs.append(dict(name=im.get('name', ''), mime=nm, uri=im.get('uri', '')[:60]))
    names_bad = [n.get('name') for n in js.get('nodes', []) if n.get('name') and any(ord(ch) > 127 for ch in n['name'])]
    flags = []
    if tris == 0: flags.append('无三角面')
    if nm_e > 0: flags.append(f'非流形边 {nm_e}')
    if unweighted > 0: flags.append(f'未加权顶点 {unweighted}')
    if badsum > 0: flags.append(f'权重和偏离 1 的顶点 {badsum}')
    if maxinf > 4: flags.append(f'每顶点最大影响 {maxinf} > 4')
    b = BUDGETS.get(budget)
    if b and tris > b: flags.append(f'三角面 {tris} 超 {budget} 预算 {b}')
    res.update(dict(meshes=len(js.get('meshes', [])), primitives=prims, triangles=int(tris), vertices=int(verts),
                    connected_components=int(comps), open_edges=open_e, nonmanifold_edges=nm_e,
                    materials=len(js.get('materials', [])), textures=len(js.get('textures', [])),
                    images=imgs, skins=len(skins), joints=max((len(s.get('joints', [])) for s in skins), default=0),
                    max_influences=maxinf, unweighted_verts=unweighted, weight_sum_off_verts=badsum,
                    extensionsUsed=ext, vrm=vrm, non_ascii_node_names=names_bad[:8],
                    bbox_min=[round(float(x), 3) for x in lo], bbox_max=[round(float(x), 3) for x in hi],
                    height=round(float(hi[1] - lo[1]), 3), flags=flags))  # glTF 是 Y-up，身高看 Y 跨度
    return res


if __name__ == '__main__':
    args = sys.argv[1:]
    path = args[0]
    budget = 'none'; jout = None
    for i, a in enumerate(args):
        if a == '--budget' and i + 1 < len(args): budget = args[i + 1].lower()
        if a == '--json' and i + 1 < len(args): jout = args[i + 1]
    r = audit(path, budget)
    print("===== GLB AUDIT =====")
    print(f"file: {r['file']} ({r['size_mb']} MB) | budget: {budget}")
    print(f"tris={r['triangles']} verts={r['vertices']} meshes={r['meshes']} prims={r['primitives']} components={r['connected_components']} open_edges={r['open_edges']} nonmanifold={r['nonmanifold_edges']}")
    print(f"materials={r['materials']} textures={r['textures']} skins={r['skins']} joints={r['joints']} max_influences={r['max_influences']} unweighted={r['unweighted_verts']} badsum={r['weight_sum_off_verts']}")
    print(f"bbox={r['bbox_min']}..{r['bbox_max']} height={r['height']}  ext={r['extensionsUsed']}  vrm={r['vrm']}")
    print("images:", r['images'])
    print("FLAGS:", ("; ".join(r['flags']) if r['flags'] else 'none'))
    if jout:
        open(jout, 'w', encoding='utf-8').write(json.dumps(r, ensure_ascii=False, indent=1))
        print('json:', jout)
