# Read before each dependency's project() (CMAKE_TOOLCHAIN_FILE, Windows only): the dependencies state old minimum
# versions (libmysofa: 3.5), under which CMake ignores CMAKE_MSVC_RUNTIME_LIBRARY — get_dependencies asks for the static
# C runtime, as phonon.dll links it (Valve's DLL imports no VC runtime), and this makes the request count.
set(CMAKE_POLICY_DEFAULT_CMP0091 NEW)
