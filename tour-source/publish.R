# Run from the repository root, or automatically after quarto render.
root <- Sys.getenv("QUARTO_PROJECT_DIR", unset = getwd())
source_dir <- file.path(root, "tour-source", "dist")
target_dir <- file.path(root, "docs", "tour")
if (!dir.exists(source_dir)) stop("Cannot find tour-source/dist; run from repository root.")
dir.create(target_dir, recursive = TRUE, showWarnings = FALSE)
items <- list.files(source_dir, full.names = TRUE, all.files = TRUE, no.. = TRUE)
if (!all(file.copy(items, target_dir, recursive = TRUE, overwrite = TRUE))) {
  stop("Failed to copy travel website into docs/tour.")
}
message("Travel website updated: docs/tour/index.html")
