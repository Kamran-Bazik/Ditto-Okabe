"""Apply the Okabe changes to a Ditto source tree at the audited commit. Usage: python -I okabe/patch.py <src>
Every edit must match exactly the expected number of times, otherwise the build stops."""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])


def edit(name, old, new, times=1):
    p = root / name
    data = p.read_bytes()
    eol = "\r\n" if b"\r\n" in data else "\n"
    old_b = old.replace("\n", eol).encode("utf-8")
    new_b = new.replace("\n", eol).encode("utf-8")
    found = data.count(old_b)
    if found != times:
        sys.exit(f"PATCH FAILED: {name}: expected {times} match(es), found {found}")
    p.write_bytes(data.replace(old_b, new_b))
    print("patched", name)


# 1. Update check setting off. (At this commit no code uses it any more; this keeps it off if that changes.)
edit("src/Options.cpp",
     'return GetProfileLong("CheckForUpdates", TRUE);',
     'return GetProfileLong("CheckForUpdates", FALSE);')

# 2. Receiving clips from other computers is off by default in every mode, not only in portable mode.
edit("src/Options.cpp",
     "BOOL CGetSetOptions::GetDisableRecieve()\n{\n\tBOOL bDefault = FALSE;",
     "BOOL CGetSetOptions::GetDisableRecieve()\n{\n\tBOOL bDefault = TRUE;")

# 3. Do not write the network password into the log.
edit("src/RecieveSocket.cpp",
     'LogSendRecieveInfo(StrF(_T("ReceiveEncryptedData:: Failed to Decrypt data password = %s"), CGetSetOptions::m_csPassword));',
     'LogSendRecieveInfo(_T("ReceiveEncryptedData:: Failed to Decrypt data"));')

# 4. After loading its own ICU extension, SQLite may not load any other DLL.
edit("src/sqlite/CppSQLite3.cpp",
     '\tsqlite3_load_extension(mpDB, "ICU_Loader.dll", "sqlite3_icu_init", &e);\n',
     '\tsqlite3_load_extension(mpDB, "ICU_Loader.dll", "sqlite3_icu_init", &e);\n'
     '\tsqlite3_enable_load_extension(mpDB, 0);\n')

# 5. The version number. Upstream stamps it into the exe afterwards with a checked-in rcedit.exe.
edit("CP_Main.rc", "VERSION 3,24,238,2", "VERSION 3,25,146,0", times=2)
edit("CP_Main.rc", '"3.24.238.2"', '"3.25.146.0 (Okabe, unofficial)"', times=2)

# 6. The exe is Ditto-Okabe.exe here. In portable mode the single-instance check goes by the exe's path; keep the old
# name in it, so that an old Ditto.exe in the same folder can't open the same database at the same time.
edit("src/CP_Main.cpp",
     '\t\tcsMutex += CGetSetOptions::GetExeFileName();\n',
     '\t\tcsMutex += CGetSetOptions::GetExeFileName();\n'
     '\t\tcsMutex.Replace(_T("\\\\Ditto-Okabe.exe"), _T("\\\\Ditto.exe"));\n')
