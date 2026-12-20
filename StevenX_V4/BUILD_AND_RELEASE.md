# Build and release checklist

1. Install Python 3.10+ with Tk support.
2. Run `py -3 -m unittest discover -s tests -v`.
3. Run `py -3 -m compileall -q Engine Libraries Studio main.py launch_studio.py`.
4. Run `py -3 main.py --version`.
5. Run `py -3 main.py Programs/HelloWorld.sx`.
6. Run `py -3 main.py Programs/ImageDemo.sx` and inspect `Output/StevenX_ImageDemo.svg`.
7. Install Pygame and test `Programs/GameDemo.sx` on a desktop with a display.
8. Launch Studio and verify open, save, run, stop, and project tree interactions on Windows.

A Windows GUI smoke test is still required on a Windows desktop before describing this source ZIP as a fully certified Windows release.
