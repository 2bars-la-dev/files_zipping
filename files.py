# # source = r"C:\Users\ADMIN\Desktop\My files\test"
# # destination = r"f:\TwoBars\eng\Programming\python\files\test"
# #
# # shutil.move(source, destination)

# import os
# import zipfile

# source_folder = r"f:\TwoBars\eng\Programming\python\files\test"
# zip_name = "test.zip"

# with zipfile.ZipFile(zip_name, "w",
#                      compression=zipfile.ZIP_DEFLATED) as newZip:

#     for folderName, subfolders, fileNames in os.walk(source_folder):

#         for fileName in fileNames:

#             file_path = os.path.join(folderName, fileName)

#             relative_path = os.path.relpath(file_path, source_folder)

#             newZip.write(file_path, arcname=relative_path)


import os
import re
import zipfile
import logging


def backupToZip(folder, backup_dir=None):

    # 1. Validate source folder
    folder = os.path.abspath(folder)

    if not os.path.isdir(folder):
        raise NotADirectoryError(
            f"Invalid source folder: {folder}"
        )

    folder_name = os.path.basename(folder)
    parent_folder = os.path.dirname(folder)

    # 2. Configure backup destination
    if backup_dir is None:
        backup_dir = os.path.join(
            parent_folder, f"{folder_name}_backups"
        )

    backup_dir = os.path.abspath(backup_dir)

    # Prevent backup destination from being inside source
    if os.path.commonpath([folder, backup_dir]) == folder:
        raise ValueError(
            "Backup destination cannot be inside source folder"
        )

    os.makedirs(backup_dir, exist_ok=True)

    # 3. Configure logging
    logging.basicConfig(
        filename=os.path.join(backup_dir, "backup.log"),
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    logging.info(f"Starting backup: {folder}")

    # 4. Find next available backup version
    version = 1

    while True:
        zip_name = os.path.join(
            backup_dir,
            f"{folder_name}_{version}.zip"
        )

        if not os.path.exists(zip_name):
            break

        version += 1

    temp_zip = zip_name + ".tmp"

    total_files = 0
    total_size = 0
    skipped_files = 0

    try:

        # 5. Create ZIP archive
        with zipfile.ZipFile(
            temp_zip,
            "w",
            compression=zipfile.ZIP_DEFLATED
        ) as newZip:

            for folderName, subfolders, fileNames in os.walk(
                folder,
                onerror=lambda error: (_ for _ in ()).throw(error)
            ):

                for fileName in fileNames:

                    file_path = os.path.join(
                        folderName, fileName
                    )

                    # 6. Skip previous backup archives
                    backup_pattern = (
                        rf"^{re.escape(folder_name)}_\d+\.zip$"
                    )

                    if re.match(
                        backup_pattern, fileName, re.IGNORECASE
                    ):
                        skipped_files += 1
                        continue

                    try:

                        if os.path.islink(file_path):
                            skipped_files += 1
                            continue

                        relative_path = os.path.relpath(
                            file_path, folder
                        )

                        file_size = os.path.getsize(file_path)

                        newZip.write(
                            file_path,
                            arcname=relative_path
                        )

                        total_files += 1
                        total_size += file_size

                    except OSError:
                        logging.exception(
                            f"Failed to add file: {file_path}"
                        )
                        raise

        # 7. Validate ZIP integrity
        with zipfile.ZipFile(temp_zip, "r") as checkZip:

            bad_file = checkZip.testzip()

            if bad_file is not None:
                raise zipfile.BadZipFile(
                    f"Corrupted archive member: {bad_file}"
                )

        # 8. Move completed archive to final name
        os.replace(temp_zip, zip_name)

        # 9. Generate backup report
        report = {
            "backup_file": zip_name,
            "files_backed_up": total_files,
            "files_skipped": skipped_files,
            "total_size_bytes": total_size,
            "version": version,
            "status": "SUCCESS"
        }

        logging.info(f"Backup completed: {zip_name}")
        logging.info(f"Backup report: {report}")

        print("\n========== BACKUP REPORT ==========")
        print(f"Status: {report['status']}")
        print(f"Backup file: {report['backup_file']}")
        print(f"Version: {report['version']}")
        print(f"Files backed up: {report['files_backed_up']}")
        print(f"Files skipped: {report['files_skipped']}")
        print(f"Total size: {report['total_size_bytes']:,} bytes")
        print("===================================")

        return report

    except Exception:

        logging.exception("Backup failed")

        # Remove incomplete temporary archive
        if os.path.exists(temp_zip):
            os.remove(temp_zip)

        raise


if __name__ == "__main__":

    source_folder = (
        r"f:\TwoBars\eng\Programming\python\files\test"
    )

    backupToZip(source_folder)
