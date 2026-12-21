# ----------------------------
# Makefile Options
# ----------------------------

NAME=malloctest

# Select option for Argument Processing at 'int main( int argc, char* argv[] )'
# 0: Simple Command Line Processing
# 1: Complex Command Line Processing - for Redirection & Quoting
LDHAS_ARG_PROCESSING = 0
LDHAS_EXIT_HANDLER = 0

# ----------------------------
#
include $(shell agondev-config --makefile)


# Exercise the library calls even for constant sizes and failure cases.
CFLAGS += -fno-builtin
