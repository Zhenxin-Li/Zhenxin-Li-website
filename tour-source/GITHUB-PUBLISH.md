# GitHub Pages 发布

网站地址：https://zhenxin-li.github.io/Zhenxin-Li-website/tour/

本目录的 dist/ 为旅行网站源码，docs/tour/ 为 GitHub Pages 发布副本。原个人主页保持原样。

## 修改和更新

在 RStudio 打开本目录 tour.Rproj，编辑 dist/ 下文件，通过 preview.R 预览。

修改完成后，在仓库根目录的 R Console 运行：

```r
source("tour-source/publish.R")
```

随后使用 Git 提交并推送：

```sh
git add tour-source docs/tour
git commit -m "Update travel map"
git push
```

项目的 Quarto post-render 钩子也会自动将旅行源码复制到 docs/tour，无需重新构建旅行网页。

D:/tour 是单独的本地副本，不会自动同步到此 Git 仓库。若在那里编辑，请将 D:/tour/dist 的内容复制到本仓库 tour-source/dist，再执行上面的发布步骤。不要提交 .Rproj.user、.Rhistory 或账号令牌。
