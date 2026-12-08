CXX ?= g++
FLAGS = -std=c++98 -O2 -Wall
SRC = src/app.cpp src/net.cpp src/main_host.cpp

build/claude360_host: $(SRC) src/app.h src/net.h src/font_data.h
	mkdir -p build
	$(CXX) $(FLAGS) $(SRC) -o $@

test: build/claude360_host
	cd build && ./claude360_host --test

shots: build/claude360_host
	mkdir -p build/shots && build/claude360_host --shots build/shots

e2e: build/claude360_host
	XBOX_TOKEN=teste python3 proxy/server.py --demo & PID=$$!; sleep 2; \
	build/claude360_host --chat 127.0.0.1 8360 teste "ola"; R=$$?; kill $$PID; exit $$R

clean:
	rm -rf build
