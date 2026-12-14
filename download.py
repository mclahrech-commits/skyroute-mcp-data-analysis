import shutil
import kagglehub

# Download latest version
path = kagglehub.dataset_download("edudev-commons-org/world-airport-network")

# Copy from the kagglehub cache into the project
shutil.copytree(path, "data", dirs_exist_ok=True)
print("Files copied to ./data")
