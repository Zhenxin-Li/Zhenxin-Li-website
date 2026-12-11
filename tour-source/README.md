# 美西漫游：本地编辑版

此目录包含已发布网站的完整静态源码、景点照片、Leaflet 地图库及 PDF 图册。无需 Node.js 构建；直接修改 dist 下的文件即可。RStudio 用于编辑 HTML、CSS、JavaScript，并通过 R 启动本地预览；此项目不是 Shiny 应用。

## 在 RStudio 使用

1. 双击 tour.Rproj，或在 RStudio 中选择 File → Open Project。
2. 首次使用，在 Console 中运行 install.packages("servr")。
3. 打开 preview.R，点击 Source，浏览器将打开 http://localhost:4321 。
4. 修改并保存文件后刷新浏览器。如果预览端口被占用，可修改 preview.R 中的 port。
5. 停止服务可在 Console 运行 servr::daemon_stop()；若服务占用 Console，可点击 Stop。

也可以直接用浏览器打开 dist/index.html，但推荐使用上述 HTTP 预览，以避免浏览器对本地文件的限制。

## 修改位置

| 文件 | 用途 |
| --- | --- |
| dist/index.html | 页面结构、预算设置控件 |
| dist/style.css | 地图、侧栏和景点详情样式 |
| dist/budget.css | 预算面板与路线推荐样式 |
| dist/data.js | 景点介绍、坐标、开放时间、门票、图片路径、来源 |
| dist/routes.js | 路线顺序、段间交通、旅游团目录 |
| dist/budget.js | 参考价格、预算计算、预算与天数筛选规则 |
| dist/budget-ui.js | 费用拆分、报价调整、预算推荐交互 |
| dist/app.js | 地图标记、选点、详情、行程与导出交互 |
| dist/assets/ | 本地照片、地图 JS/CSS 和 PDF 图册 |

保留 JavaScript 数据字段和标点结构，文件统一使用 UTF-8 编码。查看预算规则时请同时核对对应来源链接；参考价不是实时预订报价。

## 本地运行与发布

本地修改不会自动更新已发布网站。上传网站时，应上传 dist 目录中的内容；本地编辑无需原平台凭据或部署配置。本导出不包含 Git 历史、账号凭据或原站点身份配置。

照片和地图库已保存在本地。街道底图使用在线 OpenStreetMap 图块，运营商和官方链接也需要联网；断网时可切换网站中的“简图”。选点和预算设置保存在当前浏览器的本地存储中，不会自动在电脑或浏览器之间同步。

可选开发检查（需要安装 Node.js，在此目录运行）：

```text
node check.cjs
node budget-check.cjs
```
