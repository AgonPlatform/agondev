#ifndef _TIMER_H
#define _TIMER_H

#ifdef __cplusplus
extern "C" {
#endif

void delay(unsigned int ms); // Blocking delay of <ms> milliseconds, makes use of timer0

#ifdef __cplusplus
}
#endif

#endif
