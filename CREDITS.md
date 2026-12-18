# 两条河道，一卷山河

清代佚名《黄河万里图》约作于 1690–1722 年。纽约大都会艺术博物馆所藏的两卷合起来有十二米多长。原作把海、水道、田地和城池铺在绢上，山石以青绿叠色，日轮用朱色。我们借用了这种色彩关系，把画里由右向左的观看方向留给故道游览和横向长图。详见[五段原画及历史说明](reference/README.md)和[馆藏页 2006.272a, b](https://www.metmuseum.org/art/collection/search/73299)。本项目引用的五张参考图由 The Metropolitan Museum of Art, New York 以 CC0 开放。

## 画中故道

历史游览从苏北黄海岸向西，过清口、宿迁、徐州，抵开封和潼关，止于龙门。1855 年黄河在铜瓦厢决口后，经山东入渤海。程序在兰考附近把两条河道接入同一张地形网格。南支由 32 个手工经纬度控制点和衔接点插值绘出，北支取自现代河网。龙门至兰考的共用段沿用现代地形。地标名指向一带景观，河口随淤积变化，旧河线及城垣、街市、舟楫的位置均为示意。

## 现代河山

- 高程使用 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) 的 GeoTIFF 图层。第 8 级，横向 195–214，纵向 94–104，共 220 张。Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data courtesy of the U.S. National Oceanic and Atmospheric Administration. 具体来源与许可见 [Tilezen 数据说明](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md)及[署名表](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。
- 干流连接关系采用 [HydroRIVERS v1.0，亚洲](https://www.hydrosheds.org/products/hydrorivers)，HydroSHEDS，© WWF。Lehner, B. & Grill, G. (2013). [Global river hydrography and network routing](https://doi.org/10.1002/hyp.9740). *Hydrological Processes* 27, 2171–2186. 从青海源区，约东经 96.0354°、北纬 34.9354° 的 HYRIV_ID 40515879 出发，依 NEXT_DOWN 追踪 1,537 段至 40417973。河口用两个控制点延入海面。起点为选用的河网节点，未追溯每条源头细溪。仓库提供派生的艺术模型与处理程序，原始河网由构建脚本从提供方下载，使用时请遵守 [HydroSHEDS 许可](https://www.hydrosheds.org/page/license)。
- 常年水面参考 [JRC Global Surface Water v1.4](https://global-surface-water.appspot.com/download)，Occurrence，1984–2021，八幅栅格。Source: EC JRC/Google. Pekel, J.-F., Cottam, A., Gorelick, N. & Belward, A. S. (2016). [High-resolution mapping of global surface water and its long-term changes](https://doi.org/10.1038/nature20584). *Nature* 540, 418–422. 经重投影、平均采样后选取出现频率 ≥ 48% 的像元，按地貌取舍。海岸补充使用 [Natural Earth 1:10m Land](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/) 公有领域数据。
- 平面采用 WGS84 等距圆柱投影，中央经线 107.75°E，原点与标准纬度 36.5°N。东西 2,328 千米，南北 1,224 千米。水平一格 375 米，X 向东，负 Z 向北，Y 向上。水面基准设为零，山体采用相对谷底的高差，层次与陡峭程度为构图服务。
- [输入校验表](src/inputs.sha256)含 230 份下载文件。沿干流每隔一段固定一个位置，在河网附近寻找通过高频水面的连续路径。分辨率不足时，峡谷和细小河段以河网为主。为让舟筏在微缩场景中可辨，适当拓宽了主槽和停泊区。画面保留了部分现代水库，无法反推历史水位与河宽，也不适合导航或测量。

## 造型、动画和声音

上游与渤海口为本卷的延展。兰州白塔与木水车、晋陕窑洞、壶口瀑布、鹳雀楼和开封铁塔取意沿岸景物。比例、位置、朝向和时代细节按画面组织。水车会转，筏子随波起伏，船上乘客跟船一起动。岸上人物在原地轻微转身。瀑面流光、倒映、薄雾与昼夜灯色由渲染器处理，通用 GLB 材质仅保留基础色彩和几何。

《九曲行》以 D 羽为调式中心。十八小节，开篇由箫声领出，水车一段加入拨弦，至壶口以鼓点响应水声，尾声回到低音箫。全部乐音和环境声由 [Python 程序](src/music.py)合成。绘制程序与基础模型库由本系列沿用、改写，本卷单独生成地形、两条水路、镜头、音乐及所有展示媒体。
