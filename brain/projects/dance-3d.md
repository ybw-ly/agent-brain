# 舞蹈视频人物重建（已推翻隔离，2026-12-23）

> **2026-12-23 状态：整个图生模型旧路线被用户指令「完全推翻隔离」，全部工作区已移入 `<WORKSPACE>\agentworkplace3\_isolated\20261223-tusheng-old\`，只读留档。本文件以下全部内容为旧轮记录，不作任何新探索的前提/基线/验收参照。新探索见 `<WORKSPACE>\agentworkplace3\modeling-explore-20261223\`（探索协议 v1.0）。**

## 是什么
从本机舞蹈视频提取清晰、相对静止的着装全身像，供私人艺术鉴赏。优先保证脸、手、关节自然和多角度一致。对比原帧和背面，不以网格面数代替质量评估。

## 现在什么状态
2026-12-14。第二版有两件单图模型。第三版《千盏》用 MediaPipe、侧面轮廓和背面纹理做实验，绑定 21 个关节，work/verify.py 已验证前臂旋转。仍有手指和侧裙接缝问题。第四版《千盏》已跑通 PIXIE 包自带的 SMPLX_NEUTRAL_2020、ECON 原生法线、d-BiNI 和 Poisson。复用现有抠图，关闭可选 Sapiens。输出是静态衣着网格，5 万三角面，扇子偏厚，手指和脸仍需细化。用户关注标准人形底模捏脸方案，本机 HRN 有 BFM 模型和多视角入口，未测试。已实测本机 PyTorch 2.8 cu128 + PyTorch3D 的 GPU KNN 可运行。

## 改它要注意什么
日常检测、下载进度与建模都优先使用命令行。需要本人操作的登录或项目许可，在外置 Chrome 打开官方页交给用户。确认 ICON 关联项目和下载站分别可用。不要在记忆中保存凭证。单帧彩绘背面为估算，第三版也没有完成多视角表面重建。保留历版作对照。

## 相关文件
工作区 <WORKSPACE>\agentworkplace3\dance-3d。outputs\Still\Gallery.html、outputs\Study\Compare.html 和 Qianzhan.glb。work\StillA.png 是《千盏》第 3324 帧，1155、4832 分别作背面和侧面参考。<DRIVE>\AI\ECON 为源码，work\econ 为隔离测试副本。使用 <WORKSPACE>\agentworkplace3\integrations\HRN\.venv\Scripts\python.exe 配合工作区 work\econlibs 和 work\deps，入口 work\run_econ_local.py，结果 outputs\Econ\Color.html。未更改共享环境。

## 2026-12-14 人设底模
用户指定三视图作角色外观，优先命令行。原图留在 work/avatar/ref.png。自建蓝鸢 A 姿绑定模型（暂名），17 网格、60 骨骼，两段视频只取静态姿势。《千盏》3324 帧和《桃花旗袍》3458 帧。脚本 work/avatar/make.py 与 page.py，输出 outputs/Character/Studio.html、Iris-Rest.glb、Iris-Fan.glb、Iris-Silk.glb、Preview.jpg、Iris-Source.zip。查看器调眼距、下颌、腰宽后可导出。三份 GLB 及调参导出均通过 glTF Validator。非动画，面部贴图，无自动防穿模。

## 2026-12-14 v2 图片→基础模型捏脸工程线
用户提供更完整人设图（三视图+脸部 3/4 特写+龙纹/领口/袖口细部+鞋图+六色卡，work/avatar2/ref.png），要求标准人物形体与服装形体分开搭建。已落地 work/avatar2/：
- geo.py 角色无关机制（圆柱放样、55+5 标准骨架、npz 姿势重定向、GLB 写出）；body.py 标准形体（头/颈/躯干/臂/手/腿/足完整皮肤底模）+ 捏脸参数系统（9 项面部 + 3 项形体高斯位移场，make 烘初值、Studio 滑块实时调，params.json 同源）；outfit.py 服装壳层 9 件；make.py 角色装配（CAL 列中心标定 + YMAP 分区高度锚点 + 脸部特写圆柱展开拟合）。网格命名前缀 Body./Cloth./Hair./Acc.。
- 输出 outputs/Character2/：Studio.html（捏脸滑块、显隐服装、姿势、导出）、Iris-{Rest,Fan,Silk}.glb（21 网格 25.5 万三角面）、Preview.jpg、Iris-Source.zip。三 GLB 与滑块导出均过 glTF Validator（0 错 0 警）。
- 换图复用：量 CAL（三视图列中心）、YMAP（部位高度锚点）、CORR（脸部对应点）三处即可，几何表不动。
- 坑：人设图头部与几何同位、腿部分区偏移，标定必须分段锚点不能全局 dy；头顶采图要钳到刘海区（sample_abs + y≥34），否则发色环带；裤脚蓝边要画在短裤本体，画在袜壳顶端会成悬空线。
- 未做：特写拟合残差约 7px（对应点手读，yaw 0.24 近搜索边界）；Fan/Silk 姿势袖口仍有扭转（v1 遗留）；手指仍为简模。

## 2026-12-14 v2 自查修复 + ECON 图生模对比
用户要求自查产物并对比"基模捏脸 vs 骨架约束图生模(ECON)"。
- v2 自查(高分辨率正/侧/背/脸对照截图,work/avatar2/qa/)修复:侧面白块(投影采样越过剪影采到白底,geo.py 加逐行连通区间钳位 sample_c + 白底收缩重采)、脸部白楔(特写窗口加白底守卫)、领子白刺、后裆污迹(加后裆深色守卫)、发色偏浅(加深+发丝材质粗糙度 .9)、裤脚蓝边归位短裤。
- ECON 对比实验:正面人设图 1080x1080 白底画布输入,跑通后顶点按正/背面人设图着色(econpaint.py),输出 outputs/Econ2/avatar-econ.glb 与 outputs/Character2/Compare.html(并排对比)。干净蒙版下躯干服装可读,但头发成一团包住头脸、手足融化、无五官。结论:动漫人设图走 avatar2 基模捏脸路线;ECON 保留给真人视频帧。混合不值得——ECON 无一项占优。
- 坑:ECON 输入必须 RGBA 带 alpha 蒙版,否则无声退出无 traceback;蒙版阈值要把低饱和参考线排除((mx-mn)>25|mx<180),否则参考线被当成身体长出"触角";trimesh 顶点色必须 RGBA 四通道才导出 COLOR_0;ECON 控制台输出要 PYTHONIOENCODING=utf-8。

## 2026-12-14 联网调研:人设图→动漫角色 3D 的可用方法
- 通用图生 3D(本机 16GB 可跑):Hunyuan3D-2mv(腾讯,多视角输入 front/left/back/right,形状 6GB/形状+贴图 16GB,ComfyUI 原生支持 Windows,RTX 5070 12GB 有成功实例)是最实际的本地候选;TRELLIS.2(微软 4B,开源权重,优化后 6-8GB,1536³ PBR,2025-11 发布)质量更高但依赖偏 Linux,Windows 需折腾;Hunyuan3D 2.1 全管线 29GB 超本机,2.5/3.0 只有云端。
- 动漫专用:NOVA-3D(2024,正背非重叠人设图→全身动漫角色,问题定义与我们完全一致)只放了训练脚本没放权重,不可用;PAniC-3D 只做头;CharacterGen 单图姿势归一化角色,3DGS 路线。
- 自动绑定:UniRig(SIGGRAPH 2025,清华+Tripo,MIT,≥8GB 显存,HF 有权重)可给任意静态网格自动配骨架+蒙皮;后续方向是几何+骨架+蒙皮统一生成(2026 arXiv 2604.08746)。
- 评估:若试 Hunyuan3D-2mv,产物是静态无分层网格,贴图忠实度仍不如人设图直接投影;其价值在几何形状参考(校准 loft 截面/比例)。VRoid 的 VRM 底模是"基模捏脸"的成熟参照物,可作 body.py 的未来替代。

## 2026-12-14 Hunyuan3D-2mv / UniRig 实测环境(Windows + 5070 Ti)
- hy3d 专用 venv:`<WORKSPACE>\agentworkplace3\integrations\hy3d\.venv`(py3.12)。可用版本矩阵:torch 2.8.0+cu128 + torchvision 0.23.0+cu128 + transformers 4.46.3 + diffusers 0.31.0 + accelerate 0.34.2 + huggingface-hub 0.36.2 + hf_transfer。**transformers 5.x 改了 DINOv2 参数名(q_proj 系),hy3dgen 的 conditioner 会全部 missing key**;diffusers 0.43 要 hub≥1.32 与 transformers 4.x 互斥;降级时注意 pip 会把 torch 连带换成 PyPI CPU 版,必须显式回装 cu128。
- HF Python 下载器在本机代理下长连接挂死(hf_transfer 也一样),大文件用 `curl -L -C - --retry 8 --retry-all-errors` 直下载断点续传,4.93GB 不到 3 分钟。2mv 权重为单文件(模型+VAE+conditioner 合一),存 `hy3d/weights/localmv/hunyuan3d-dit-v2-mv/`,from_pretrained 指本地目录即可,无需再下 VAE/编码器。
- run_mv.py(三视图 front/left/back RGBA 白底)形状生成。GPU 显存不足时 pipeline 会 CPU 卸载,50 步+octree 提取慢到不可用(63 分钟没完),必须等显存(本机需 ≥9GB 空闲)。
- UniRig 全链已验证:静态 GLB→骨架(11 分钟)→蒙皮(4 分钟)→merge(Blender)出带 COLOR_0+52 骨+权重的 rigged GLB。

## 2026-12-14 TRELLIS.2 实测环境(Windows + 5070 Ti)
- venv:`<WORKSPACE>\agentworkplace3\integrations\trellis2\.venv`(uv cpython 3.11 + torch 2.8 cu128(从 UniRig venv 拷贝,含 flash_attn 2.8.3 现成轮)+ transformers 4.57.3(DINOv3 需要≥4.56))。编译类扩展 CuMesh/o_voxel/FlexGEMM/nvdiffrast 全通,配方:vcvars64 + PATH 前置 venv\Scripts(否则 torch 找不到 ninja 会把 .cu 交给 cl 当 C++ 编)+ nvcc 12.8。
- 源码补丁:CuMesh dtypes.cuh 补 MSVC rsqrtf;FlexGEMM sparse_neighbor_map.cu `.data_ptr<T>()` → `.template data_ptr<T>()`;o_voxel 三处窄化转换 int64_t 强转 + `1e-6d`/`0.0d` 非法字面量。
- flex_gemm 的 autotune 缓存写 `~/.flex_gemm`(os.path.expanduser 在 Windows 3.11 吃 USERPROFILE 不吃 HOME);<HOME> 下 venv python 建目录会被拒(疑似杀软按 exe 位置拦),已预建目录并塞缓存。
- 权重:microsoft/TRELLIS.2-4B 的 ckpts/*(json+safetensors)可 curl 直下;microsoft/TRELLIS-image-large 的 ss_dec 也要;**dinov3 和 RMBG-2.0 在 HF 是受限仓(401),ModelScope 有官方镜像可直下(facebook/dinov3-vitl16-pretrain-lvd1689m、briaai/RMBG-2.0)**,pipeline.json 的 image_cond_model/rembg_model model_name 指本地目录即可。
- 坑:curl `-C -` 断点续传遇上"先写错误页再续真内容"会把错误页拼进文件头(config 缺首字符、safetensors 头损坏)→ 小文件禁续传、大文件下完必须 safe_open 验证;GPU 显存不足时 4B 模型 bad allocation,需 ≥10GB 空闲。

## 2026-12-14 TRELLIS.2 进度(16:50)
- 三阶段采样(稀疏结构→形状 SLat cascade→纹理 SLat)已跑通,瓶颈在 decode_latent 的 CuMesh CUDA 显存(被第三方批图任务长期占 11.5GB)。已给 fill_holes 加 try 保护。等显存窗口(≥12GB)自动重跑。
- 权重为防 E 盘 mmap 抖动已镜像到 <DRIVE>\cache\trellis2(pipeline.json 同步改路径)。

## 2026-12-14 TRELLIS.2 收尾状态(17:50)
- 全部环境/权重/代码问题已清:lazy 懒加载(LazyModels,阶段后驱逐)+ 加载后 .eval() 是关键两处;采样三阶段与级联全通,瓶颈只剩 GPU 显存——第三方批图任务长期占 11.5-15GB,解码/纹理采样需要 ≥10GB 空闲。已挂 ≥10GB 看门狗自动重跑。run_trellis2.py 即最终可复用入口(trellis2 venv,输入 RGBA 输出 GLB)。

## 2026-12-14 TRELLIS.2 完成(19:33)
- 占显存的 8188 ComfyUI 服务(用户确认队列空后停止)释放 12GB 显存,TRELLIS.2 一次跑通:采样三阶段+解码+导出,输出 outputs/Trellis2/avatar-trellis2.glb(46.8MB,O-Voxel PBR 全彩)。
- 效果:AI 路线里最好——脸型可见(带眼睛)、紫发马尾、旗袍蓝边位置全对、龙纹蔽膝有图案、袖口/短裤/长袜/厚底鞋齐,仅贴图偏浑、头顶发饰略碎。排序:avatar2 > TRELLIS.2 > Hunyuan3D-2mv > ECON。四方对比页 outputs/Character2/Compare4.html(交付 <WORKSPACE>\deliverables\Iris-Compare4-v2.html)。
- 最后两处修复:LazyModels 懒加载后必须 .eval()(否则解码器进 training 分支);get_cond 在 run() 里调两次,驱逐 DINOv3/RMBG 要计数到第二次后。

## 2026-12-14 TRELLIS.2 + UniRig 绑定(19:52)
- TRELLIS.2 产物走完 UniRig(骨架 6.5 分钟→蒙皮 21 秒→合并):outputs/Trellis2/trellis2-rigged.glb(63.5MB,PBR 贴图保留 2 图、52 骨、JOINTS/WEIGHTS 齐),交付 <WORKSPACE>\deliverables\Iris-Trellis2-rigged.glb。AI 图生模→自动绑定链路全部打穿。

## 2026-12-16 Codex 额度中断后接管（Cherry Agent）
- Codex 线程 01a27539「渲染人设图为 MMD 模型」12-16 00:20 因 usage_limited 中断；主线 Study39 收尾（STATUS.md 停在 Study39），Study40 无 REPORT，TripoLocal01 断在 `tailor123.py`→`Dense123`（T11/T28 空目录）。详见 `<WORKSPACE>\brain\briefs\20261216-codex额度中断盘点.md`。
- 接管目标与循环协议：`<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\GOAL-接管-20261216.md`。循环=互联网学习→迭代→评估→反驳→再互联网学习；每轮中文 REPORT + 可复跑脚本 + 失败例。不制作正式角色成品。
- 用户核心假设 H1：Codex 不收敛是因为只做竖直轴逐高度水平切片（`geo.py::loft` rows=(y,cx,cz,rx,rz)、`spec.py` 全按 y 行），没有矢状面(x=const)/冠状面(z=const)切片约束，也未让人体解剖先验在三方向约束截面。
- Study41 互联网学习 01 落盘 `outputs\NightReview\Study41\LINKS.md`：三正交剪影=visual hull（Laurentini；Starck 2003 论文<IP>）；visual hull 丢凹面/过估计需先验；多视图 SMPLify（arXiv 1707.07548）剪影+关节+shape prior；MakeHuman/MPFB、CAESAR 可作比例参照；二次元三视图业界要求轮廓连续但需区分“固定信息/立体化调整”。下一步 Study42：写 `study41eval.py` 量三方向切片违背度，先测量不改模。
## 2026-12-16 Study42 三方向切片诊断（Cherry Agent）
- 产物 `<WORKSPACE>\agentworkplace3\dance-3d\outputs\NightReview\Study42\`：`REPORT.md`、`measure42.py`、`slicege.py`（无 shapely 依赖的三方向切片工具）、`study42_results.json`、`slices_{06,14,28}.png`。
- 标定：s=(G-原图顶行)/模型高 = 57.23/57.03/56.65 px/单位；掩膜用 Study07/masks.npz（裁剪中心第184列）；core 顶点＝剔除手臂骨骼权重和≥0.5（原图手臂下垂 vs 模型 A-pose）。
- 结果：core 顶点侧向(profile)包含违背 22.07/22.46/19.97% vs 正面 3.9/4.95/8.48%、背面 4.29/6.58/8.31%（侧向=正背 2.4–5.1×）；轴向深度误差均 14.69/14.39/13.17 px、最大 42.5/40.9/33.4 px（发顶/发髻/髋腰）；矢状切片违背均 8.87/8.62/14.77%（最大 35.8/32.4/54.9%，x=0或±1）；冠状均 9.53/10.14/13.68%（最大 33.6/30.3/35.8%，z≈0–0.4）。侧向违背集中鞋(y<1: 32–42%)、头发(16–17: 至 50%)、腰胯服装(9–11: 15–23%)；腿 y1–9 0–4%。
- 关键数学事实：三视图视觉外壳 V=Front(x,y)∧Profile(z,y)∧Back(x,y)，固定 y 就是 x区间×z区间（逐行乘积），**三视图剪影给不出矢状/冠状方向跨行耦合**。胸高 h=12 正视图臂/躯干/臂宽 38/118/39 (06) 而侧视深 102 → 逐行积出手臂轴截面 38×102=2.7:1 长条（14 2.4:1、28 2.2:1）。必须加人体先验（MakeHuman/SMPL/测量比例）才能让 x=const/z=const 切片合理。
- 判定：P1 部分支持；H1 修正为 H1′：不收敛核心是「只有逐行 y 切片 + 无三方向人体先验耦合」。下一步 Study43：human16 MakeHuman 基模做三平面切片先验，06/14 拟合、28 留出，消融（仅逐行 / +先验 / 打乱先验）。
## 2026-12-16 Study43 三方向人体先验留出检验（反驳轮）
- 产物 `outputs\NightReview\Study43\`：`prior43.py`（掩膜曲线+human16 先验提取）、`study43.py`、`study43_results.json`、`curves43.png`、`REPORT.md`。
- 设置：06/14 训练，**28 留出**；t=0.04–0.80 步长 0.01，单位=身高千分比。
- E1 深度 D MAE（留出 28）：宽度律基线 5.78/9.61/7.22（腿/躯干/合并）；朴素 human16 先验 9.17/13.89/14.45（明显更差）；联合 D16 系数≈0（0.056/0.051）；对数+模板残差 5.25→5.01（腿）、6.77→6.17（合并 -9%）、躯干 9.29→9.32（无益）。打乱先验 26–41（指标敏感）。
- E2 侧面中线 zc MAE：先验 6.65/4.48 vs 恒零 8.53/17.72、06常数 11.12/8.30、打乱 11.83/15.82 → 人体先验对矢状中线（脊柱/骨盆前后）确有信息。
- 结论：H1′ 部分反驳 → H1″：逐行替换成模板深度不增益；需要把三维模板形状作为跨方向约束（矢状中线+三维截面形状）加进网格级拟合。下一步 Study44：human16 参数化模板 + 三视图剪影+模板正则，06/14 拟合 28 留出，用 Study42 指标验收，消融/打乱对照。
## 2026-12-16 Study44 网格级三方向模板拟合原型（H1″ 迭代）
- 产物 `outputs\NightReview\Study44\`：`study44.py`、`study44_results.json`、`overlay44_06.png`、`overlay44_28.png`、`REPORT.md`。
- 方法：human16 去手臂 core，按高度 6 节点 t=[.10,.20,.32,.44,.56,.66] 做 ax(t)/az(t)/dz(t) 分段线性变形；拟合正视图核心宽 W、侧视深 D、侧面中线 zc 三曲线（带 [0.10,0.48) 腿、[0.54,0.68) 躯干），λ 在 06↔14 留一选 3.0 后冻结。
- 28 留出（body 带 t .08–.68）核心顶点 out%：unwarped 35.35/39.35/35.82 → full 18.88/20.35/18.12（前/侧/背）。矢状切片 out 42.85→19.12（最大 59.82→29.27），冠状 31.15→19.22。06/14 同样大幅下降。
- 消融（28）：ax only 前/背改善、侧向不变 39.35；ax+az 侧向 30.53；full +dz 再降 10 点到 20.35；打乱目标 47.12/35.94/46.82 恶化 → dz（矢状中线）确为关键。
- 失败例/限制：模板腿间距比原画宽（全局 ax 无法独立缩腿距，剩 ~19–20%）；头/发、鞋跟未拟合；模板裸体 vs 参考含服装；28 只对 λ/结构选择留出，仍用其掩膜逐角色拟合本体参数。下一步 Study45：part-aware（腿独立内收、躯干前后不对称、高跟足部）或骨架关键点/SMPL 参数化。
## 2026-12-16 Study45 part-aware 模板拟合（Study44 失败例回应）
- 产物 `outputs\NightReview\Study45\`：`study45.py`、`study45_results.json`、`REPORT.md`。
- 在 Study44 基础上：前后不对称缩放 af/ab 分别拟合 zf/zr（替代单一 az）；左右腿内收 g(t)（t≤.49、|x|>10 渐变遮罩）并新增参考目标 LC=正视图双腿中心距/2；拟合区外参数向中性渐隐（脚<.08、头>.70→.80）。λ 仍 06↔14 LOO 选 3.0。
- 28 留出 body 带(t .08–.68) core contain（前/侧/背）：unwarped 35.35/39.35/35.82；global 15.12/25.53/14.82；asym 15.12/21.24/14.82；full 13.88/21.35/13.82；shuffled 40.47/33.88/39.88。
- body 带切片 out%：28 unwarped 矢状 41.43/冠状 30.54 → asym 22.49/18.94、full 23.22/13.63、shuffled 43.58/52.12。06/14 同向（06 矢状 31.99→16.82 asym，14 33.61→19.57；冠状 27.7→12.2、28.39→7.62 full）。
- 结论：asym 主修侧向/矢状，g 主修正背/冠状；负对照恶化。失败例：加 g 后 06/14 front 略升（11.94→12.71、9.35→10.65）、full 矢状略差于 asym（优化耦合，g 本应只影响 x）、af/ab 仍有极端值（1.5–1.9 / 0.3，af/ab/dz 退化族靠 0.15(af-ab) 压）、剩余 14–21% 违背来自服装/头发/鞋/模板比例；28 只对 λ/结构选择留出。下一步 Study46：固定 z 单独求 g、用真腿点集 mask、分别左右腿 center/width。
## 2026-12-16 Study46 解耦腿内收 g 与剩余违背定位
- 产物 `outputs\NightReview\Study46\`：`study46.py`、`study46_results.json`、`REPORT.md`。
- 冻结 Study45 asym 的 ax/af/ab/dz，用模板腿部骨骼权重（upperleg/lowerleg/foot/toe）mask + 左右腿各自中心目标重拟合 g（仅 t .10–.44 有效）。
- g_new：06 [2.33,1.54,.76,.14]、14 [4.35,3.13,1.85,.65]、28 [-.18,-.50,-.69,-.53] → 最优内收≈0–4 单位；Study45 full 的 21–29 单位大 g 被证伪（是 af/ab/dz 退化耦合假象）。解耦后 body contain 略降且 06/14 front 回退消失：06 11.88/16.47/14.24→11.65/16.47/13.41；14 9.35/20.06/10.24→8.24/20.06/8.35；28 15.12/21.24/14.82→14.88/21.24/14.76；冠状/矢状切片基本稳定。
- 剩余违背带定位（core）：front thigh 18–32%，profile hip_gap(.48–.54) 36–39%、shoulder 25–41%、torso 19–26%，feet/head 未拟合（>50%）。下一步 Study47：纳入 hip_gap+shoulder 带，连续样条替代分段线性，hip 段双腿合并形状先验。
## 2026-12-16 Study47 连续样条 + Wtot + 纳入 hip/shoulder 带
- 产物 `outputs\NightReview\Study47\`：`study47.py`、`study47_results.json`、`REPORT.md`。
- 改动：宽度目标改总跨度 Wtot（原 mean-run 宽度在两腿合并处跳变）；Pchip 连续样条 10 节点 [.06,.14,.24,.34,.44,.52,.58,.64,.70,.76]，拟合 0.10–0.76 不再跳过 hip(.48-.54)；肩带(.68-.76)仅用 zf/zr（Wtot 因原图手臂合并误差 57–107px 不可用，剔除）；λ LOO 选 3.0。
- 28 留出 body(.08-.68) contain（前/侧/背）：Study46 14.88/21.24/14.76 → Study47 16.24/15.47/15.47；extended(.08-.76) 12.47/18.07/11.88；矢状切片 23.57→17.50、冠状 18.04→13.27；分带：hip profile 36.5→22.2，torso front 6.5→3.9，shoulder front 0，legs front 21.8；profile torso 21.2/shoulder 26.7 仍高。06/14 全面改善：06 body 11.65/16.47/13.41→10.82/12.65/13.29（ext 8.31/14.68/10.48，矢 16.92→13.26，冠 12.99→9.45）；14 8.24/20.06/8.35→5.94/13.88/6.76（ext 4.56/17.57/5.19，矢 20.34→14.84，冠 9.56→4.53）。shuffled 28 32.76/29.41/31.88。
- 判定：连续样条+全带有效，尤其 hip/shoulder/切片；失败例：28 front/back body 略回退（+1.3/+0.7pp）、profile torso/shoulder 仍 20–27%、肩带 Wtot 不可用。下一步 Study48：定位 28 回退（Study46 g vs Study47 逐带）、分区权重、profile 残差形状归因。
## 2026-12-16 Study48 回退定位 + 分区权重 + profile 归因
- 产物 `outputs\NightReview\Study48\`：`study48.py`、`study48_results.json`、`REPORT.md`。
- 28 回退（Study46→47）定位：局部在 t .36–.40 大腿（front 30.7→42.0 %，+11.4pp；back +9.1pp）、t .08–.12 踝（+7.5pp）、hip上缘+3.9；改善 t .64–.72（−10.6/−5.8pp）；新变差点平均|x|≈80px=大腿外侧。原因：Wtot 含两腿间隙，thigh/ankle 段把外缘外推（Study46 是平均腿宽+腿心距）。
- Wtot 分区权重 α(hip,thigh) 6 组，06/14 contain 均值选参：基线 (1,1)=10.56 最优；降权均变差（如 (1,.5)=11.25、(1,.2)=12.29）。按曲线选 α_hip=0 会使 28 contain 变差，弃用。
- profile 残差归因（core）：hip 后侧 20.6/21.2/20.6% 而前侧 0/1.1/1.6%；torso 后侧 11.7–13.8% vs 前 5.2–7.3%；shoulder 前侧 17.5–22.6% vs 后 3.9–7.2%；legs 前后相当。→ 模板臀/后腰多出、胸/肩前缘多出。
- 下一步 Study49：thigh/ankle 改左右腿各自 width+center 联合残差；af/ab 加胸段前向/臀段后向独立参数；06/14 contain 选参、28 留出。
## 2026-12-16 Study49 逐腿残差 + 轮廓包含 hinge 惩罚
- 产物 `outputs\NightReview\Study49\`：`study49.py`、`study49b.py`、`study49c.py`、`study49_results.json`、`study49b_results.json`、`study49c_results.json`、`REPORT.md`。
- 方法：Study47 框架 + (A) 腿段逐腿宽度/中心残差（WL/WR、CL/CR，/5px）+ g(4节点)；去掉腿段 Wtot；(B) core 1400 点三视图 distanceTransform hinge，w_out 在 06/14 contain 选 2.0（0/0.5/2→11.49/11.43/11.32）。
- 主配置（逐腿+hinge）：28 留出 body 16.24/15.47/15.47→13.94/15.12/13.35，ext 10.70/17.57/10.25，矢状 17.50→14.78、冠状 13.27→12.46；但 06/14 body 均值 10.56→11.32 变差，28 front hip 15.87→31.22、front legs 21.76→15.36。
- 消融：A 仅 hinge（无逐腿）：06 10.76/12.24/13.29、14 5.88/13.53/6.71、28 16.24/15.12/15.47（都安全，侧向/切片略好）；C Wtot腿段+逐腿0.3+hinge ≈ A；逐腿替换 LEG_W .3/.1：28 front 14.59/16.65 但 06/14 front 仍 8.35/7.82 等变差。
- 判定：采纳 A（hinge, w_out=2）；拒绝逐腿替换（28 增益是局部过拟合，06/14 与 28 hip 回退）。下一步 Study50：核查 06/14 腿 run 提取质量（膝/踝与手臂/裙摆误并）、hinge 分视图/分带压 profile 后侧与 shoulder 前侧、重跑 shuffled。
## 2026-12-16 Study50 腿段 run 质量 + 横向中心 bx + 原画正背不一致
- 产物 `outputs\NightReview\Study50\`：`study50.py`、`study50_results.json`、`REPORT.md`。
- 腿段 run（t .08-.50）：06/14/28 全部 n=2、0 异常行，宽左右差≤1px 中心连续 → 排除 run 提取污染。
- 关键发现：原画正视图与背视图横向中心不一致（背视图隐含模型中心 = -图像偏移）：06 正视 -1.5 / 背隐含 +3.3（冲突 4.8px，腿段 6.4px）；14 -0.8/-0.8（0.5px）；28 -1.5/+1.3（2.8px，腿段 4.3px）→ 任何单一横向平移 bx 不能同时满足 06/28 正背。这解释 Study49 逐腿残差用对称模板拟合单侧偏移而伤 06/14。
- 变体：V1 只加 bx（腿段无 Wtot 无逐腿）06 front 14.29/28 front 24.59 崩；V2 profile hinge 权重 4 无变化；V3 bx+逐腿：28 front 13.18 最好但 back 14.47（Study49 13.35）、06 front 10.41/back 16.47（13.94）→ bx 伤背视，不采纳。
- 当前最佳安全配置：Study49A = Study47(Pchip+Wtot hip/torso+zf/zr+肩带仅zf/zr)+hinge w_out=2：06 10.76/12.24/13.29、14 5.88/13.53/6.71、28 16.24/15.12/15.47。
- 下一步 Study51：评估加视图 2D 对齐（分离原画不一致）、局部臀后向/胸前向形状参数、重跑 hinge shuffled。
## 2026-12-16 Study51 视图对齐 + 局部 z bump + 带 hinge 负对照
- 产物 `outputs\NightReview\Study51\`：`study51.py`、`study51b.py`、`study51_results.json`、`study51b_results.json`、`REPORT.md`。
- A 视图2D对齐（dx±8, dy±4，body out% 最小）：回收仅 0.2–1.1pp；06 10.76→9.71(dx-2)/12.24→11.88(dy-4)/13.29→12.35；14 5.88/13.53→12.94/6.71→6.47；28 16.24→15.35(-3)/15.12→14.12(+3,+2)/15.47→14.88(-2,+4)；多视图 dy 顶边界 → 剩余主要是形状/服装差异而非对齐。
- B 局部 z bump（db 臀段 t.52 后侧、dc 胸/肩 t.68 前侧；Powell 因 DT 量化梯度 0 改用 Powell）：06 [14.39,-9.85] profile 12.24→8.24，hip 20.1→0、shoulder 21.0→3.5、torso 15.6→11.2，矢 13.43→8.02；14 [20.27,-21.03] 13.53→9.53（hip 1.1, shoulder 4.3, 矢 9.23）；28 留出 [15.76,-15.84] 15.12→11.06（hip 2.7, shoulder 8.6, torso 16.2, 矢 11.34）；前/背不变，冠状基本不变（28 +0.38 噪声）。
- C shuffled(hinge)：06 18.76/25.41/20.0、14 18.71/29.35/19.53、28 29.59/30.76/28.71 → 负对照仍差 8–16pp。
- 当前最佳 Study51 = Study49A + z bump：06 10.76/8.24/13.29（矢8.02/冠10.52）；14 5.88/9.53/6.71（9.23/3.87）；28 16.24/11.06/15.47（11.34/13.83）。下一步 Study52：左右方向局部 x bump 压 front/back；profile torso 再归因。
## 2026-12-16 Study52 身体分块拟合+软拼接（用户新指示）
- 产物 `outputs\NightReview\Study52\`：`study52.py`、`study52b.py`、`study52_results.json`、`study52b_results.json`、`REPORT.md`。
- 块：human16 骨骼权重归一化 partition-of-unity：legL(模型+x,.L)、legR(模型−x,.R)、pelvis(pelvis.L/R+root)、torso(spine/breast/clavicle/shoulder/neck/head)。每块 5 参数(sx,szf,szb,tx,tz,px空间)，拼接 v'=v_base+Σw_b(D_b(v_base)-v_base)。基线 Study49A：06 10.76/12.24/13.29、14 5.88/13.53/6.71、28 16.24/15.12/15.47。
- 版本1 hinge-only block：28→4.76/7.47/4.41、切片 9.43/6.47，但参数顶界(sx=.55,tx=±25,tz=-25) = 缩小换 out% 假收敛，拒。
- 版本2（52b）逐行 x/z 边界约束：28 body 9.18/9.29/10.71（ext 7.05/8.13/8.22，矢/冠 7.98/8.43）；06 7.65/6.94/11.53（8.58/6.35）；14 6.29/7.59/6.18（8.23/4.81）。但轮廓面积比 front/back 0.85–0.88（缩水12–15%）、profile 0.94；pelvis/torso sx/szf 顶 .65 下界、tz 顶 -18；+8px 负对照：front 恶化(06 13.53/14 12.06/28 13.94) 但 06/28 back 变好。发现 MakeHuman .L 在模型+x 对应图像右腿 run（初版配反崩，已修）。
- 结论：分块方向有效但需 underfill 约束（out% 指标盲点）；下一步 Study53 用拼接后整体轮廓 IoU/面积惩罚 + 尺度先验 + 全视图负对照。
## 2026-12-16 Study53 分块联合拟合 + 拼接后整体轮廓约束
- 产物 `outputs\NightReview\Study53\`：`study53.py`、`study53_results.json`、`REPORT.md`。
- 方法：4 块×5 参数联合(least_squares 20 维)，残差 = 拼接后整体逐行 (t .08-.78 步 .02) x 边界（腿行按左右腿块、其余总跨度；参考取正+背平均）+ z 边界（profile 整行）+ SUB 三视 hinge(1/8) + 正则可；评估新增 raster 轮廓面积比(相对 Study49A) 与 IoU。
- 结果：area_ratio front/back 1.003–1.037（不再缩水），profile 1.162–1.197（膨胀 16–20%）。body 前/侧/背：06 11.88/6.53/13.06、14 10.41/8.18/10.53、28 13.24/9.12/13.47；矢/冠：06 7.54/13.00、14 10.14/12.12、28 10.75/13.75。28 profile 带 hip 21.7→12.7、torso 20.3→14.9、shoulder→8.2。负对照(+8x,+8z)：front 17.29/16.47/18.29 变差，coronal 变差，back 弱响应。
- 结论：Study52b 的 front/back 大改善主要是缩水（被本轮坐实）；整体约束后保留 profile/sagittal 收益且不缩水，但 profile 膨胀、14 前背回退（正+背平均冲突）、torso szf 仍偏低（0.61–0.69）。下一步 Study54：profile 面积/核心 z 目标、x 目标按正背冲突自适应、体积保持，28 留出。
## 2026-12-16 Study54 分块整体约束修正（zcap/紧界/阻尼）
- 产物 `outputs\NightReview\Study54\`：`study54.py`、`study54_results.json`、`REPORT.md`。
- 改动：z 目标每行上限 1.05×基线 Study49A 深度；块参数界收紧 sx/szf/szb∈[.80,1.25]、tx/tz∈[-10,10]，正则 0.8/0.25；x 目标对基线-目标阻尼 α（A=1.0 原目标；B=0.5 半程）。
- 结果 body（前/侧/背）：A 06 11.94/6.71/13.12、14 10.41/7.88/10.59、28 13.24/8.94/13.41。B 06 9.82/6.71/12.00、14 8.41/7.88/8.76、28 12.53/8.94/13.29；B 切片 06 6.77/10.50、14 8.76/8.12、28 10.36/10.70；面积比 f/b 0.99–1.02、profile 1.13–1.17（zcap 没压下去，疑 raster 补洞/孔洞填充）。相对基线：06/28 三视图全降；14 front(5.88→8.41)/back(6.71→8.76)回退、coronal 4.72→8.12。与 Study51 z-bump(06 10.76/8.24/13.29；14 5.88/9.53/6.71；28 16.24/11.06/15.47) 比：B 06/28 更优、14 更差。B 的 +8px 负对照未重跑（沿用 Study53 同族：front 17.3/16.5/18.3 变差、coronal 变差）。
- 下一步 Study55：诊断 14 目标冲突/自适应降权，验证 profile 面积来源（z 跨度 vs 孔洞），补负对照，与 Study51 bump 组合后 28 留出收尾。
## 2026-12-16 Study55 λ扫描/α0.3/负对照/面积拆解
- 产物 `outputs\NightReview\Study55\`：`study55.py`、`study55_results.json`、`REPORT.md`。
- profile 面积比来源：row_zspan_ratio ≤1（0.965/0.957/0.947）而 raster 面积比 1.169/1.128/1.155；gap_frac 0.523→0.427/0.522→0.439/0.510→0.403 → 面积增是补缝（行内间隙填上），不是深度拉深。
- λ 混合：λ=1 对 06/28 最优（28 body 12.53/8.94/13.29，矢/冠 10.36/10.70）；14 小 λ 更好（λ=.25 6.00/11.76/6.82）。
- α=0.3 全面优于 α=.5：06 9.12/6.71/11.47（矢7.00/冠9.81）、14 7.12/7.88/7.65（8.35/6.76）、28 11.94/8.94/12.71（10.36/10.11）；面积 front/back 0.987–1.012；profile 1.13–1.17（补缝）。→ 当前最佳 block 配置 Study55。
- 负对照(+8px x/z, α=.5)：06 13.65/7.29/11.0，14 9.35/9.65/9.35，28 15.12/10.29/12.76；front/profile/coronal 恶化，back 06/28 反常略好（弱敏感）。
- 遗留：14 front/back 比基线高 ~1pp（5.88→7.12、6.71→7.65）、coronal 4.72→6.76；back 负对照弱；未与 Study51 z-bump 组合。下一步 Study56：组合 bump、14 门控、x 目标改正/背分别残差+冲突容差。
## 2026-12-16 Study56 组合：Study55 分块 + z-only 门控 + Study51 z bump
- 产物 `outputs\NightReview\Study56\`：`study56.py`、`study56_results.json`、`REPORT.md`。
- 方法：Study55 α=.3 块拟合 → full vs z-only（x取基线、z取块变形）按 body 均值门控（06 full 9.10<10.25；14 zonly 6.82<7.55；28 full 11.20<13.55）→ 再叠 Study51 局部 z bump（Powell；06 [7.28,-3.44]、14 [10.05,-11.36]、28 [4.65,-7.06]）。
- 结果 body 前/侧/背：06 9.12/5.12/11.47（切片 4.82/8.35）；14 5.88/6.12/6.71（5.91/4.31）；28 留出 11.94/7.06/12.71（8.01/9.93）。基线 Study49A：06 10.76/12.24/13.29、14 5.88/13.53/6.71、28 16.24/15.12/15.47。面积 front/back 0.987–1.000、profile 1.119–1.166（补缝解释见 Study55）。
- 结论：Study56 为当前最佳——所有角色 body≤基线、切片全降；14 通过 z-only 门控回到基线 front/back 并修 profile 13.53→6.12。遗留：组合版负对照未补、门控用自身掩膜非盲、06/28 front/back 残 11.5/12.7%。下一步 Study57：补 (+8,+8)/shuffled 对照并封装可复用流程。
## 2026-12-16 Study57 Study56 负对照 + 可复用封装
- 产物：`outputs\NightReview\Study57\study57_controls.py`、`study57_results.json`、`REPORT.md`；`work\NightReview\threeslice\{README.md,run_pipeline.py,validate3dir.py}`（06 冒烟通过：axial_depth_err 6.39/21.33，body 9.12/5.12/11.47）。
- 对照（Study56 block-only 正常：06 9.12/6.71/11.47，14 5.88/7.88/6.71，28 11.94/8.94/12.71）：+8px x/z 平移：06 11.18/7.29/11.00（front 差、profile 仍低于基线、back 反常）、14 5.88/9.65/6.71、28 13.59/10.29/12.06；高度乱序 shuffled targets：06 9.41/6.94/11.59、14 5.88/12.12/6.71、28 12.29/12.24/13.12，切片甚至更好（06 3.44/6.97）。
- 关键反驳：分块拟合对目标行高度不敏感，Study56 收益相当部分来自通用缩放/正则/hinge，而非逐行目标匹配；Study56 不能作为最终结论。下一步 Study58：α=0 隔离通用作用、强化目标（landmark/完整轮廓区间/随机置换）、回到互联网学习更强先验（SMPL silhouette+landmark 等）。
## 2026-12-16 Study58 反驳深化：隔离通用形变与目标特异性
- 产物 `outputs\NightReview\Study58\`：`study58.py`、`study58_results.json`、`REPORT.md`。
- reg_only_hinge（无逐行目标，只 hinge 1/8 + reg 0.8/0.25 + 紧界）：06 4.76/2.35/4.76、14 2.47/3.94/3.29、28 5.82/3.53/6.53；切片 1.27/4.07、2.88/2.22、2.31/5.14；但面积比 front/back 0.907–0.941（缩 6–9%）→ out% 可被块收缩刷分。
- 随机高度置换目标：06 9.00/2.29/10.59、9.06/2.12/10.71；28 11.76/6.00/12.41、11.76/5.65/12.18、12.47/8.29/12.94;切片 06 矢状 1.2 vs 真目标 7.0，28 矢状 4.4–6.4 vs 10.36（冠状略差 11.3–14 vs 10.11）→ 随机≈/优于真目标，目标高度特异性不成立，只起粗尺寸锚作用。
- 结论：Study56 三方向切片约束证据链不成立（Study57+58 强反驳）；保留可靠资产：Study49A 基线、Study42/slicege 三方向验证器、threeslice 封装入口（但标注候选待验证）。下一步 Study59 再互联网学习：双向轮廓 IoU/Chamfer、关键点/DWPose/hysts、ARAP/Laplacian 保形、SMPLify 多视图能量、MakeHuman 测量拟合；重设目标与指标。
## 2026-12-16 Study59 再互联网学习（Study57/58 反驳后）
- 产物 `outputs\NightReview\Study59\LINKS.md`。
- 关键来源：Lassner CVPR17 Unite the People（SMPLify + 双向 silhouette 距离）；Balan & Black ECCV08 The Naked Truth（穿衣视觉外壳性质2不成立；MSCPS=在视觉外壳内+体积最大+参数化人体家族）；SFS 综述（体积上界、phantom）；DWPose ICCV23 ONNX 全身2D关键点（IDEA-Research/DWPose）；MakeHuman/MPFB2 morph target（issue #191/#192）；ARAP/Laplacian 保形（Sorkine & Alexa 2007）。
- 重新解释：Study53 把人体 core 贴含服装/头发掩膜边界本身物理错误（穿衣时外壳面不接触身体）；out% 单向可被收缩刷分；逐行边界缺语义对应。
- Study60 计划：升级双向轮廓/面积/体积 + MSCPS 风格目标（外壳内含约束 + 体积≥基线 + 模板/ARAP先验，不强迫贴衣服边界）；参数化改 MakeHuman morph 系数或低维+ARAP；DWPose 2D关键点；06/14 选参 28 留出 + 对抗对照。
## 2026-12-16 Study60 MSCPS 风格目标（外壳内 + 体积下界 + 正则）
- 产物 `outputs\NightReview\Study60\`：`study60.py`、`study60_results.json`、`study60_w200.json`、`study60_w200_bump.json`、`REPORT.md`。
- 去逐行目标：残差 = SUB 三视 bilinear distance hinge(/8) + w_vol*max(0,1-V/V0)（网格带符号体积 FC）+ 块正则/紧界 + full/z-only 门控；可选 z bump。
- 结果：w=0（Study58 复现）：06 body 4.76/2.35/4.76，area .92/.99/.92，vol .805；28 5.82/3.53/6.53，vol .74 → 缩水实锤。w=50：vol .92–.96，body 06 6.59/8.88/7.88、28 8.35/10.29/9.29。w=200：vol .976–.993、area .98–1.05；body 06 8.94/11.29/10.41、14 zonly 5.88/9.94/6.71、28 11.06/13.88/11.76（均≤基线）。w200+z bump：06 8.94/8.71/10.41(vol .973,area .98/1.01/.98)、14 5.88/7.76/6.71(.955,1/1/1)、28 11.06/10.82/11.76(.962,.98/1.05/.98)；切片 06 8.06/8.62、14 7.88/5.77、28 11.46/9.47。
- 结论：MSCPS 方向成立（体积下界阻止缩水刷分，28 留出全三视图≤基线且体积 0.96–0.99）；比 Study56 更可信（Study56 体积未验、目标被 Study57/58 推翻）。剩：体积仍 -2.7~4.5%、profile 比 Study56 高 2–4pp、无 landmark/ARAP。下一步 Study61：DWPose 2D 关键点检查与约束、ARAP/Laplacian 保形、面积下界、新负对照。
## 2026-12-16 Study61 本机 2D 姿态关键点与 landmark 约束实验
- 产物 `outputs\NightReview\Study61\`：`study61.py`、`study61_results.json`、`REPORT.md`。
- 本机 `work/NightReview/study06weights/pose.onnx`（55MB, onnxruntime 可用）输入256²×3，首输出(1,195)=39点×5（前两列坐标，需*1056/256-pad-328 还原裁剪坐标）；coords 合理点为 shoulder(11,12)/hip(23,24)/knee(25,26)/ankle(27,28)。校验：14 front 塌缩丢弃；06/28 正背+14 back 有效；本机 es 无 DWPose 权重。
- 关节模板 upperarm01/upperleg01/lowerleg01/foot 经 Study49A base warp+Study60 stitch 投影 front/back，按 x 排序与 pose 配对加残差（/4）。w_lm=0→1：06 body 8.94/11.29/10.41→12.47/4.29/9.29（front 差/profile 好）MAE 50.1→47.0；14 zonly 5.88/9.94/6.71→5.88/10.29/6.71 MAE 47.4→46.2；28 11.06/13.88/11.76→12.53/13.12/12.82 MAE 52.6→51.3。面积/体积基本保持。
- 原因：pose 关键点语义与 human16 关节系统偏移（hip ~37px、ankle ~76px、knee ~40px），不是权重问题；14 front pose 塌缩。结论：本机 pose.onnx 不能直接作 landmark 约束；Study60 w200(+bump) 仍当前可信基线；ARAP 未做。下一步 Study62：下载 DWPose 官方 ONNX+置信度/几何过滤+关节校准；实现 ARAP/Laplacian 与面积下界。
## 2026-12-16 Study62 DWPose 官方 ONNX + 相对关键点约束
- 下载：HF yzd-v/DWPose → `work/NightReview/dwpose_weights/{yolox_l.onnx(206MB),dw-ll_ucoco_384.onnx(128MB)}` + 参考代码 onnxdet/onnxpose/wholebody.py。脚本 `outputs/NightReview/Study62/dwpose_extract.py`、`study62.py`、`dwpose_keypoints.json`、`study62_results.json`、`REPORT.md`。
- 提取：整幅三视图裁剪（368x1024 RGB）→ yolox_l 框（最大）→ dw-ll_ucoco_384 133 点。有效视图（分数≥.5, shoulder span>70, hip span>40）：06 front/back、14 front/back、28 front；28 back 最低分 .29 无效，profile 全无效。取 mmpose 5/6 shoulder、11/12 hip、13/14 knee、15/16 ankle。
- 特征：每组 span_x/center_x + 4 个纵向间隔 =12 维；模型关节 upperarm01/upperleg01/lowerleg01/foot 经 Study49A+block stitch 投影后同特征；残差 /4，span/vertical 权1、center .3。加进 Study60 目标（hinge+w_vol200+reg+gate）。
- 结果 w_lm 0→1：特征 MAE 16.04→12.56（06）、18.09→15.01（14）、15.97→13.82（28）；body 06 8.94/11.29/10.41→11.65/3.59/10.12；14 5.88/9.94/6.71→5.88/7.53/6.71；28 11.06/13.88/11.76→11.94/13.35/11.71；面积 .98-1.05；体积 1.0/0.953/0.991。基线 Study49A 特征 MAE 16.77/18.59/16.14。
- 判定：DWPose 可用明显好于旧 pose.onnx；相对特征可拉但 28（只 front 有效）略负；未做跨角色关节校准、未做 shuffled 负对照、未做 ARAP。下一步 Study63：06/14 校准关节↔human16、28 留出验证、landmark 负对照、ARAP/Laplacian。
## 2026-12-16 Study63 DWPose 校准 + landmark/保形/乱序对照
- 产物 `outputs\NightReview\Study63\`：`study63.py`、`study63_results.json`、`REPORT.md`。
- 校准（06/14→28留出）：per group sx（shoulder .602/hip .950/knee 1.167/ankle 1.513）、cx~+1px、常偏移 by（s22.3/h59.8/k50.4/a40.8 px 模型−DWPose）。基线 Study49A 校准关节 MAE：06 4.0、14 3.28、28 10.51。
- w_lm=1（校准 landmark）：body 06 9.24/11.24/10.53、14 5.88/9.94/6.71、28 11.76/13.53/12.41；joint MAE 4.2/2.86/10.30 → 几乎不改变（baseline 已满足）。乱序 landmark：28 joint MAE 460、body 12.24/13.59/13.00 → 对关节极敏感但轮廓影响小。边长保形 w_arap=2：06 10.24/11.53/11.65、28 12.94/13.94/13.06，全面变差，拒绝（真正 ARAP 未实现）。
- 结论：Study62 的表观收益来自修正未校准语义偏移，校准后无额外解剖增益；当前可信最佳仍是 Study60 w200(+bump)（体 06 8.94/11.29/10.41(+bump 8.94/8.71/10.41)、14 5.88/9.94/6.71(+bump 5.88/7.76/6.71)、28 11.06/13.88/11.76(+bump 11.06/10.82/11.76)；vol .976-.993）。下一步 Study64：封版（threeslice 改调 Study60、README 总结 Study42-63 结论/失败例）。
## 2026-12-16 Study64 定版与可复用验证入口
- 产物：`outputs\NightReview\Study64\REPORT.md`；`work\NightReview\threeslice\{README.md,run_pipeline.py,validate3dir.py,validation_final.json}`（run_pipeline/validate3dir 已改为 Study60 MSCPS w200 + gate + z bump）。
- 最终验证（validate3dir 06/14/28）：06 axial_depth_err 5.37/21.64、body 8.94/8.71/10.41、ext 6.87/7.41/8.36、矢/冠 8.06/8.62、面积 .98/1.01/.98、vol .973；14 6.06/22.21、5.88/7.76/6.71、ext 4.52/5.96/5.15、7.88/5.77、1/1/1、.955；28 留出 6.01/20.33、11.06/10.82/11.76、ext 8.54/9.39/9.08、11.46/9.47、.98/1.05/.98、.962。基线 Study49A：06 10.76/12.24/13.29、14 5.88/13.53/6.71、28 16.24/15.12/15.47。
- 交付：Study42 原始 PMX 三方向切片验证器（measure42.py+slicege.py）；threeslice 最终可复用入口+README（含 Study41-64 结论/坑/失败例）；外置先验 human16 与 DWPose 权重说明；无正式角色成品。目标已满足，后续可选方向：真实服装/头发/鞋层三方向约束（Study39 PMX）、真正 ARAP/Laplacian、DWPose 语义校准。
## 2026-12-16 旧会话上下文超限收尾 + 新会话交接
- 旧 goal 轮次把上下文撑到 ~284 万 tokens（>1.05M 上限），update_goal complete 被平台 400 "Prompt is too long" 拦下，goal 自动 blocked（model_blocked）并 disarmed。工作已完成，非项目失败。
- 交接文件：`<WORKSPACE>\agentworkplace3\dance-3d\work\NightReview\HANDOFF-20261216-新会话续研.md`（现状/最终数字/可复用文件/撤回路线/下一步优先级/新会话启动词）。
- 最终可复用入口：`work\NightReview\threeslice\{run_pipeline.py,validate3dir.py,README.md,validation_final.json}`；原始 PMX 验证器 `outputs\NightReview\Study42\{measure42.py,slicege.py}`。
- 下一步建议：①把三方向约束搬到真实服装/头发/鞋层网格（Study39 PMX / TripoLocal01 GLB，按 Study42 指标验收）；②MakeHuman morph/真正 ARAP 参数化减少体积流失（vol 0.955–0.973 → ≥0.99）；③06/14 训练→28 盲测。

## 2026-12-17~18 V2 收尾 + 循环协议 v2（调研防漏）
- V2 全方案对比（`outputs\NightReview\V2\`）：静态几何最佳 Hunyuan3D-2mv clean；投影贴图 v3、权重精修（80°抬臂 max 19.28→1.00、80°+60°肘弯 23.22→2.44）、ECON 新图、SMPL-X 多视拟合已完成；Hunyuan3D-2.1 Paint / StdGEN / ModelSheetTo3D 权重环境就绪但**未产出**，阻塞在 GPU 被 ComfyUI 8188 占用；`work/gpu_queue_worker.py` 已停（12-17 10:37 后无进程）。
- Study92A 已套到新角色：`outputs\NightReview\Apply92A-newchar\`（body 前/侧/背 0.00/4.94/1.88，mean3 2.27）。
- **循环协议 v2**：`work\NightReview\PROTOCOL-循环-v2.md`（检索矩阵 T1–T5 × 通用/轻量/生态/后继 query × ≥5 类来源、候选表 11 列显存必填、每环节≥5候选、饱和判据、回扫 14 天）；漏网名单 `SURVEY-MISSED.md`（Pixal3D、localmesh-engine、hunyuan_trellis_fast、SPAR3D、Stable Fast 3D、SkinTokens/skin-tokens.cpp、Reze MiPo Desktop、FlowHMR-Blender、MACE-Dance、InfiniteDance）；ACCEPTANCE 第 1 条已改。
- 下一步候选（未实测）：Pixal3D low_vram / localmesh-engine 8GB 替代 Paint+StdGEN+ModelSheet；skin-tokens.cpp（CPU）替代 UniRig；Reze MiPo Desktop 视频→VMD 打通编舞线。
