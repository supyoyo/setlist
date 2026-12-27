#include <stdio.h>
#include <stdlib.h>
#include <cairo.h>
#include <jpeglib.h>
/* RGBA pixels of a JPEG file, or NULL. The caller frees them. */
static inline unsigned char *read_jpeg(const char *path, int *w, int *h) {
    FILE *f = fopen(path, "rb"); if (!f) return NULL;
    struct jpeg_decompress_struct c; struct jpeg_error_mgr e;
    c.err = jpeg_std_error(&e); jpeg_create_decompress(&c); jpeg_stdio_src(&c, f); jpeg_read_header(&c, TRUE);
    c.out_color_space = JCS_EXT_RGBA; jpeg_start_decompress(&c); *w = c.output_width; *h = c.output_height;
    unsigned char *out = (unsigned char *)malloc((size_t)*w * *h * 4);
    while (c.output_scanline < c.output_height) { unsigned char *row = out + (size_t)c.output_scanline * *w * 4; jpeg_read_scanlines(&c, &row, 1); }
    jpeg_finish_decompress(&c); jpeg_destroy_decompress(&c); fclose(f); return out;
}
