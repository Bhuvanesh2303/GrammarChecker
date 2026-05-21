import os
import shutil

def zip_project():
    source_dir = os.path.dirname(os.path.abspath(__file__))
    zip_name = "GrammarCheckerDeploy"
    zip_path = os.path.join(source_dir, zip_name)
    
    # Files/folders to exclude
    exclude = {"__pycache__", ".git", ".gemini", f"{zip_name}.zip", "zip_project.py"}
    
    # Create a temporary directory to build the zip contents
    temp_dir = os.path.join(source_dir, "temp_deploy")
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)
    
    # Copy files
    print(f"Copying files to {temp_dir}...")
    for item in os.listdir(source_dir):
        if item not in exclude and not item.startswith("."):
            s = os.path.join(source_dir, item)
            d = os.path.join(temp_dir, item)
            if os.path.isdir(s):
                shutil.copytree(s, d, ignore=shutil.ignore_patterns(*exclude))
            else:
                shutil.copy2(s, d)
                
    print(f"Zipping into {zip_name}.zip...")
    shutil.make_archive(zip_path, 'zip', temp_dir)
    
    # Clean up temp dir
    shutil.rmtree(temp_dir)
    
    print(f"Success! Project packaged as {zip_name}.zip")
    print("You can now upload this zip file to your deployment server.")

if __name__ == "__main__":
    zip_project()
