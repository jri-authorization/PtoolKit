#!/bin/bash
#
# Build script for jriext.so (NonStop Guardian/OSS shared library)
# Run from: PtoolKit/PtoolKit/build
# Output:   PtoolKit/PtoolKit/dll/jriext.so
#

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="${SCRIPT_DIR}"
DLL_DIR="${SCRIPT_DIR}/../dll"
DLL_SRC_DIR="${SCRIPT_DIR}/../dll"

# C compiler flags (NonStop c89)
CFLAGS="-Wextensions -Wcall_shared -Wsystype=oss -Wtarget=tns/x -Wallow_cplusplus_comments"

# Source files (in dll directory)
SOURCES="current.c enscribe.c pathsend.c process.c receive.c"

# Change to dll directory for compilation (so #include and paths work as expected)
cd "${DLL_SRC_DIR}"

# Compile each .c to .o
for src in ${SOURCES}; do
  echo "Compiling ${src}..."
  c89 ${CFLAGS} -c -o "${src%.c}.o" "${src}"
done

# Link: create jriext.so in dll directory
echo "Linking jriext.so..."
xld current.o enscribe.o pathsend.o process.o receive.o -o jriext.so \
  -set SYSTYPE OSS \
  -set HIGHPIN ON \
  -set CPlusPlusDialect neutral \
  -dll \
  -lcre \
  -lcrtl \
  -export_all

# Move jriext.so if xld created it in current dir (dll/)
if [ -f "jriext.so" ]; then
  echo "Created: ${DLL_DIR}/jriext.so"
fi

echo "Build completed successfully."
