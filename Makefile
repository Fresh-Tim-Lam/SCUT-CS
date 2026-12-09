%FILE_PATH = trula.cpp
%FILE_NAME = trula
%CC = g++
%CCFLAGS = -Wall -Wextra -Wpedantic -std=c++17
%LDFLAGS = -lpthread



run:
	%CC %CCFLAGS -o %FILE_NAME %FILE_PATH %LDFLAGS
	./%FILE_NAME
	@echo "done"
