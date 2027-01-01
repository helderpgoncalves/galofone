/* Galofone on a phone: live European Portuguese speech to text. The model is inside the library.
 * One listener belongs to one thread at a time; do not call it from the audio callback itself. */
#ifndef GALOFONE_H
#define GALOFONE_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

typedef struct galofone galofone;

/* rate: samples a second of the sound to come, 8000 to 192000. NULL if it cannot start. */
galofone *galofone_new(uint32_t rate);
/* Mono sound between -1 and 1. Returns "" when nothing changed, else two lines: text that is final and is to be added,
 * then the text still open, which replaces the one before. Valid until the next call. */
const char *galofone_push(galofone *g, const float *samples, size_t n);
/* No more sound: what was still open becomes final. */
const char *galofone_finish(galofone *g);
void galofone_free(galofone *g);

#ifdef __cplusplus
}
#endif
#endif
