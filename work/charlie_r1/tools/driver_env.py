"""Keep region-camera calculations and LPIPS on the CPU while Godot takes the shared GPU."""
import os
os.environ['LPIPS_DEVICE']='cpu'
import r15lib
r15lib.DEV='cpu'
