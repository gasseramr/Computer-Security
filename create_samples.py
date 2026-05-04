import os

def create_samples(directory="sample_files"):
    if not os.path.exists(directory):
        os.makedirs(directory)
    
    # Normal file
    with open(os.path.join(directory, "normal.txt"), "w") as f:
        f.write("This is a normal file.")
    
    # Large file (approx 1MB)
    with open(os.path.join(directory, "large.bin"), "wb") as f:
        f.write(os.urandom(1024 * 1024))
    
    # Empty file
    with open(os.path.join(directory, "empty.txt"), "w") as f:
        f.write("")

    print(f"Sample files created in {directory}/")

if __name__ == "__main__":
    create_samples()
