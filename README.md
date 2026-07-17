# Tadoku Exporter (IN PROGRESS)

Export Tadoku's free book library to PDFs and/or images.

## Usage

Nothing actually works right now, but this is how it is intended to work once completed. Subject to change, of course.

The recommended way to use tadoku-exporter is with [uv](https://docs.astral.sh/uv/getting-started/installation/). After installing uv, you can use uvx to run tadoku-exporter:

```
uvx tadoku-exporter ./export
```

By default, this will export the collection into the following format:

```
export/
└── pdfs/
    ├── 00-start/
    │   ├── book_title_a.pdf
    │   └── book_title_b.pdf
    ├── 0-zero/
    │   └── book_title_c.pdf
    ├── 1-one/
    └── ...
```

If you pass the `--images` flag, it will export each page as an image into a separate folder:

```
export/
├── pdfs/
│   └── ...
└── images/
    └── 00-start/
        └── book_title_a/
            ├── 00.png
            └── 01.png
```

Passing the `--cbz` flag will make each book into an uncompressed .cbz file, which can easily be imported into a reader, or OCRed using mokuro. Note that this automatically processes the PDFs into images as well.

You can export individual levels with the `--level` (`-l`) parameter, which can be used multiple times:

```
uvx tadoku-exporter --level start ./export
uvx tadoku-exporter -l zero -l four ./export
```
