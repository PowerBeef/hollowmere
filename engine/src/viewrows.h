// SPDX-License-Identifier: MIT
// The rows of the 3D view, for the C code and the assembly alike: ROW0..ROW1-1
// are drawn, a margin for head bob and shake around the rows the cinema bars
// leave in sight (VIS0..VIS1-1, engine.h). The eye line is above row HORIZON,
// a little above the middle of the view, like looking slightly down.
#ifndef VIEWROWS_H
#define VIEWROWS_H
#define ROW0    14
#define ROW1    136
#define HORIZON 68
#endif
