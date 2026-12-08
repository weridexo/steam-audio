# Read inside each dependency's project() (CMAKE_TOOLCHAIN_FILE, Windows only), before its languages are enabled — when
# CMake records how it picks the MSVC runtime. The dependencies state old minimum versions (libmysofa: 3.5), under
# which CMake ignores CMAKE_MSVC_RUNTIME_LIBRARY; get_dependencies asks for the static C runtime, as phonon.dll links it
# (Valve's DLL imports no VC runtime), and this makes the request count. A policy DEFAULT would come too late: it is
# applied by cmake_minimum_required, which runs before this file.
cmake_policy(SET CMP0091 NEW)
