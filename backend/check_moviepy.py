
try:
    import moviepy.video.fx as vfx
    print(dir(vfx))
except ImportError as e:
    print(e)
