import pathlib

here = pathlib.Path(__file__).parent
three = pathlib.Path(r"D:\自己项目\千里江山\node_modules\three\build\three.module.min.js").read_text(encoding="utf-8")
assert "</script" not in three.lower(), "three source contains </script"
app = (here / "app.html").read_text(encoding="utf-8")
out = app.replace("<!--THREE-->", three)
assert out != app
(here / "index.html").write_text(out, encoding="utf-8")
print("wrote", (here / "index.html").stat().st_size, "bytes")
