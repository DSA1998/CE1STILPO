#!/bin/sh
T=`mktemp`
sed 1,4d $0|unxz|g++ -std=c++23 -O3 -march=native -pthread -xc++ - -o$T
$T;rm $T;exit
