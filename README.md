# belle-gles2-ui

A small **OpenGL ES 2.0 drawing layer and cover flow demo** for native Symbian Belle apps, built with the
old **GCCE 3.4.3 and the S60 3.2 SDK** on Linux. It keeps lists, covers and sliders moving at the screen's
own rate instead of composing every frame on the CPU.

It started as the first step of the new interface of [RetroYTM](https://github.com/RetroSym/RetroYTM).

![The demo on a Nokia 808](docs/demo.jpg)

## Status

- **Nokia 808 PureView:** the demo in this repo was built and run on a real phone. Swipes ran at 61 to 66
  frames per second, with about 0.5 ms of drawing per frame and no gap over 25 ms.
- **Other phones: not tested.** It needs `libGLESv2` and a Belle style screen, so S60 3rd Edition phones
  such as the N79 and N82 cannot run it.

## What is in it

| File | What it does |
|---|---|
| `src/gl2d.h`, `src/gl2d.cpp` | The painter. One shader draws pictures, flat and gradient fills, text bitmaps, rounded corners and soft shadows. It can turn the whole layout sideways without changing the window. |
| `src/flow.h`, `src/flow.cpp` | The demo app: cover flow with reflections, an album page, springs, flings, turning with the orientation sensor, and a frame time log. |
| `make_demo.py` | Makes sample covers and the album list, or uses your own covers. |
| `build.sh` | Builds and packs the `.sis`. |

## Using the painter

```cpp
CGl2d* gl = CGl2d::NewL(Window(), Size());
gl->Begin();
// texture, x, y, w, h, top colour, bottom colour, alpha, corner radius
gl->Shadow(40, 60, 180, 180, 24, 0.5f);
gl->Rect(cover, 40, 60, 180, 180, 0xFFFFFF, 0xFFFFFF, 1, 8);
gl->Rect(gl->White(), 0, 580, 360, 60, 0x26262A, 0x1C1C1E, 1);
gl->End();      // swaps; waits for the screen, so it is also the frame clock
```

## Lessons from the phone

- Never open or decode a picture on the drawing thread. `CImageDecoder::FileNewL` alone takes 50 to 80 ms.
  The demo decodes on a worker thread and only uploads the finished pixels.
- Do one slow job per frame at most (one text picture or one upload).
- Let `eglSwapBuffers` be the clock, and stop drawing when nothing moves.
- Use springs that are exact for any frame time, so a slow frame never makes things jump.
- Keep a portrait window and turn your own drawing for landscape: no black flash, and it can fade.
- The S60 3.2 SDK has no GLES 2 files. `build.sh` takes the headers and `.dso` files from the Belle SDK and
  adds them under new names. Nothing in the 3.2 SDK is replaced.

See also [graphics memory and error -12017](docs/graphics-memory.md): what covers, surfaces and the video decoder take on a Nokia 808, and how to measure it.

## Build

You need the [symbian-s60v3-toolchain](https://github.com/RetroSym/symbian-s60v3-toolchain) and the Belle SDK
files. Nokia's files are not in this repo.

```sh
SDK=/path/to/symbian-sdk BELLE=/path/to/belle_sdk/epoc32 TOOLS=/path/to/tools sh build.sh 0.1.1
python3 make_demo.py        # needs Pillow; or: python3 make_demo.py FOLDER_WITH_COVERS
```

`TOOLS` holds Python 2 and ensymble; see the top of `build.sh`.

1. Copy `demo/FlowDemo` to the phone as `E:\FlowDemo`.
2. Install `dist/FlowTest.sis` (self-signed) and open **Flow test**.
3. Swipe. Frame times are in `E:\FlowDemo\log.txt`.

Use your own UID in your app; `0xE7A3D518` belongs to this demo.

## Tests

There are no PC tests: the check is the frame log on a phone.

## Support

belle-gles2-ui is free. If it is useful to you, you can support its development.

[![Support on Patreon](https://img.shields.io/badge/Support%20on-Patreon-F96854?style=for-the-badge&logo=patreon&logoColor=white)](https://www.patreon.com/c/manojanasuri)

## Credit

If you build on this, a link back to this repository is appreciated.

## License

MIT, see `LICENSE`. The fonts, headers and libraries of Nokia and Khronos are not included.
