# Temporary Backgrounds Directory

This directory is used by the Streamlit web interface to store temporarily uploaded background images.

## Purpose

When users upload background images through the web interface, they are saved here temporarily for processing.

## Cleanup

Files in this directory can be safely deleted after processing is complete. The system will recreate this directory as needed.

## Contents

- **Uploaded backgrounds**: `bg_<filename>`
- **Solid color backgrounds**: `solid_<hexcolor>.png`

These files are used during video processing and can be removed periodically to free up space.
