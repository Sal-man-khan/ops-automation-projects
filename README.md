# Operations Automation Projects

This repository contains representative Python automation projects built to reduce manual operational work, improve file handling consistency, and standardize repeatable back-office workflows.

These scripts reflect the kinds of internal automation, workflow logic, and file-routing systems used to support operations-heavy environments. The emphasis is on practical execution: monitoring incoming files, extracting identifiers, organizing outputs, handling exceptions, and reducing repetitive admin effort.

## What is included

### 1. OBDA (ONLINE BUSINESS DEPOSIT ACCOUNT) Processor (Single Worker)
A file-watching automation script that monitors a Downloads folder for incoming ZIP files that match a defined naming pattern. Once detected, it:
- extracts the ZIP contents
- visits an internal admin page using Selenium
- pulls the corresponding OBDA identifier
- renames the extracted folder using the business ID
- runs a batch file when present
- routes the final output into `pending`, `complete`, or `errored`

This is useful as a representative example of operational automation that combines browser automation, file system logic, and exception handling.

### 2. OBDA Processor (Multithreaded)
A parallelized version of the same workflow designed to process multiple incoming files at once. This version uses a thread pool so higher volumes can be handled more efficiently.

This demonstrates:
- workflow scaling
- concurrent task handling
- structured status routing
- operational throughput optimization

### 3. Desktop File Sorter
A lightweight file organization script that sorts files into category folders based on their extension.

Useful as a simple example of:
- repetitive task reduction
- file categorization logic
- local workflow cleanup

### 4. Downloads Sorter by Date and Type
A more structured sorter that moves downloaded files into dated folders and organizes them further by file type.

