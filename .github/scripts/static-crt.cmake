# Windows dependencies only (CMAKE_TOOLCHAIN_FILE in the Dependencies step). get_dependencies asks for the static C
# runtime (CMAKE_MSVC_RUNTIME_LIBRARY), as phonon.dll links it — Valve's DLL imports no VC runtime — but libmysofa and
# pffft state minimum versions older than 3.15, under which CMake ignores that variable and compiles with /MD. The
# rules override below is read after CMake's own MSVC defaults, so it can turn their /MD into /MT; where a dependency
# is under the new rule its flags carry no /MD, and nothing changes.
set(CMAKE_USER_MAKE_RULES_OVERRIDE "${CMAKE_CURRENT_LIST_DIR}/static-crt-flags.cmake")
