/* SPDX-License-Identifier: MPL-2.0 */

#ifndef MORPHEUS_ASCII_CTYPE_H
#define MORPHEUS_ASCII_CTYPE_H

/*
 * Include this header instead of <ctype.h>.
 *
 * Beta Code, Latin words and the stem data are ASCII, but the functions of
 * <ctype.h> follow the locale of the program that loads the library. Under a
 * Turkish one, tolower('I') is not 'i', and *In* had no analysis. Python
 * applies the locale of the user when it starts.
 *
 * Emscripten has the C locale only: its modules keep the functions of the
 * system, and so the bytes that are checked in.
 */

#include <ctype.h>

#ifndef __EMSCRIPTEN__

static inline int morpheus_ascii_isdigit(int c)
{
	return(c >= '0' && c <= '9');
}

static inline int morpheus_ascii_isupper(int c)
{
	return(c >= 'A' && c <= 'Z');
}

static inline int morpheus_ascii_islower(int c)
{
	return(c >= 'a' && c <= 'z');
}

static inline int morpheus_ascii_isalpha(int c)
{
	return(morpheus_ascii_isupper(c) || morpheus_ascii_islower(c));
}

static inline int morpheus_ascii_isalnum(int c)
{
	return(morpheus_ascii_isalpha(c) || morpheus_ascii_isdigit(c));
}

static inline int morpheus_ascii_isspace(int c)
{
	return(c == ' ' || (c >= '\t' && c <= '\r'));
}

static inline int morpheus_ascii_ispunct(int c)
{
	return(c > ' ' && c < 0x7f && !morpheus_ascii_isalnum(c));
}

static inline int morpheus_ascii_tolower(int c)
{
	return(morpheus_ascii_isupper(c) ? c-'A'+'a' : c);
}

static inline int morpheus_ascii_toupper(int c)
{
	return(morpheus_ascii_islower(c) ? c-'a'+'A' : c);
}

#undef isdigit
#undef isupper
#undef islower
#undef isalpha
#undef isalnum
#undef isspace
#undef ispunct
#undef tolower
#undef toupper
#define isdigit(c) morpheus_ascii_isdigit(c)
#define isupper(c) morpheus_ascii_isupper(c)
#define islower(c) morpheus_ascii_islower(c)
#define isalpha(c) morpheus_ascii_isalpha(c)
#define isalnum(c) morpheus_ascii_isalnum(c)
#define isspace(c) morpheus_ascii_isspace(c)
#define ispunct(c) morpheus_ascii_ispunct(c)
#define tolower(c) morpheus_ascii_tolower(c)
#define toupper(c) morpheus_ascii_toupper(c)

#endif

#endif
