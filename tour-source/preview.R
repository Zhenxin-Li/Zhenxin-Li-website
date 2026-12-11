# 在 RStudio 打开 tour.Rproj，再运行此文件。
# 首次使用请在 Console 运行：install.packages("servr")
if (!requireNamespace("servr", quietly = TRUE)) {
  stop('请先运行 install.packages("servr")，然后重新运行本文件。')
}
servr::httd(dir = "dist", port = 4321, browser = TRUE)
