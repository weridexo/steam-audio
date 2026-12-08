# See static-crt.cmake: CMake's MSVC defaults with the DLL runtime (/MD, /MDd) turned into the static one (/MT, /MTd).
foreach(lang C CXX)
    foreach(config DEBUG RELEASE MINSIZEREL RELWITHDEBINFO)
        string(REPLACE "/MD" "/MT" CMAKE_${lang}_FLAGS_${config}_INIT "${CMAKE_${lang}_FLAGS_${config}_INIT}")
    endforeach()
endforeach()
