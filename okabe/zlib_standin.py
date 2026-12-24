"""Use a zlib built from source instead of upstream's prebuilt 2017 NuGet packages (zlib 1.2.11, libpng).
Usage: python -I okabe/zlib_standin.py <ditto src> <zlib dir with zlib.lib, zlib.h, zconf.h>
libpng is imported by the project file but no code uses it, so it gets an empty stand-in."""
import pathlib
import shutil
import sys

src, zlib = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">\n'
LINK = f"""  <ItemDefinitionGroup>
    <ClCompile><AdditionalIncludeDirectories>{zlib};%(AdditionalIncludeDirectories)</AdditionalIncludeDirectories></ClCompile>
    <Link><AdditionalDependencies>{zlib}\\zlib.lib;%(AdditionalDependencies)</AdditionalDependencies></Link>
  </ItemDefinitionGroup>
"""
for name, version in (("zlib-msvc-x86", "1.2.11.8900"), ("zlib-msvc-x64", "1.2.11.8900"),
                      ("libpng-msvc-x86", "1.6.33.8807"), ("libpng-msvc-x64", "1.6.33.8807")):
    d = src / "packages" / f"{name}.{version}" / "build" / "native"
    d.mkdir(parents=True)
    (d / f"{name}.targets").write_text(HEAD + (LINK if name == "zlib-msvc-x64" else "") + "</Project>\n", encoding="utf-8")
for h in ("zlib.h", "zconf.h"):
    if not (src / "src" / "zlib" / h).is_file():
        sys.exit(f"{h} is not where it was expected")
    shutil.copyfile(zlib / h, src / "src" / "zlib" / h)
print("zlib stand-in ready")
