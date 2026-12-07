---
title: Google Drive file over 10 MB into a cloud session (connector limit)
tags: google-drive, download, large-file, 10mb, connector, video
saved: 2026-12-07
---

# Google Drive file over 10 MB into a cloud session (connector limit)

## Problem
Google Drive connector download_file_content: 'This file is over Google's 10 MB limit for downloads through this connector'. drive.google.com is blocked by the proxy (connect_rejected), and drive.usercontent.google.com redirects to accounts.google.com ServiceLogin for private files.

## Solution
Ask the owner to set the folder's General access to 'Anyone with the link' (Viewer) themselves (the connector's share_file call may be refused by auto mode). Then: curl -sS -L -o <NAME>.mp4 'https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t' (file IDs from search_files with parentId = '<FOLDER_ID>'). Tell the owner to set access back to Restricted after download.

## Tried first (did not work)
download_file_content (10 MB cap); read_file_content (empty for video without transcript); drive.google.com/uc (host blocked); share_file via connector (refused by auto-mode classifier)

## How to check it worked
HTTP 200 and size_download equals Drive fileSize; ffprobe opens the file

## When this does not apply
Files the owner does not want link-shared even briefly; then use a Local session or chat upload
