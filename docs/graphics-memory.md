# Graphics memory and error -12017

Measured on a Nokia 808 PureView with RetroTube on 2026-12-27.

The graphics chip has its own memory, separate from the RAM: 131064 KB on the 808. Textures, window
surfaces and the video decoder share it. When too little is free, `CVideoPlayerUtility::Prepare` ends
with **-12017** (`KErrMMPartialPlayback`): the sound could be prepared, the picture could not. The same
file plays when more is free, and the free RAM says nothing about it (274 MB were free).

| | Memory |
|---|---|
| In use before a video opens | 110 to 123 MB, of which about 99 MB has no owner EGL can name |
| More while a video plays, 640x360 | about 13.3 MB |
| 240p | about 12.6 MB |
| 144p | about 9.3 MB |
| One 352x198 RGB565 cover plus a 146x82 copy | about 163 KB |

With 48 covers kept the app held 15.2 MB and 360p failed. With 20 it held 10.7 MB and the same video played.

## It can fill up over time

These numbers were taken when the phone had been on for about 23 hours. After a restart 41 MB was in use
instead of 117 MB, and videos were ready in about 0.7 s instead of 2 to 2.5 s. What fills the memory is
not known. Starting RetroTube, playing a 360p video and ending it four times left nothing behind
(48.7 MB in use before each video). So on -12017, restart the phone first.

## Asking for the numbers

`EGL_NOK_resource_profiling2` gives the total, the used amount and the share of each process:

```cpp
typedef EGLBoolean (*TMemQuery)(EGLDisplay, EGLint, EGLint*, EGLint, EGLint*);
TMemQuery q = (TMemQuery)eglGetProcAddress("eglQueryProfilingDataNOK");
EGLint* d = new EGLint[1024];
EGLint n = 0;
if (q && d && q(eglGetDisplay(EGL_DEFAULT_DISPLAY), 3, d, 1024, &n)) { /* pairs: attribute, value */ }
delete[] d;
```

- 0x3070 total, 0x3071 used, 0x3072 process id, 0x3073 its private and 0x3074 its shared memory, in bytes.
- The process id is 64 bits long, so it takes two values after its attribute.
- Asked with bits 1 (the total alone) before `eglMakeCurrent`, the 808 gave no total. Bits 3 with a context works.

RetroTube's `native-app/gpu/gl2d.cpp` (`GpuMemLog`, `FindLowMem`) has complete code that writes this to a log.

## What helped

- Keep few textures while a video is up.
- On -12017 open the next smaller stream at the same position.
- Below 64 MB in all, use smaller covers and a smaller text texture. This was only tried on the 808 with
  the mode forced on, not on a phone that has so little.
