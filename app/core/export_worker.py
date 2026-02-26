import oracledb
import pandas as pd
import xlsxwriter
import time
import csv
from PyQt6.QtCore import QThread, pyqtSignal

class ExportWorker(QThread):
    # Signals for UI updates
    progress = pyqtSignal(int)          # Percentage or total rows processed
    status = pyqtSignal(str)            # Status message (time, speed, etc)
    finished = pyqtSignal(bool, str)    # success, message
    
    def __init__(self, db_details, query, file_path, file_format, chunk_size):
        super().__init__()
        self.db_details = db_details
        self.query = query
        self.file_path = file_path
        self.file_format = file_format
        self.chunk_size = chunk_size
        self._is_cancelled = False
        
    def cancel(self):
        """Request the worker to stop processing."""
        self._is_cancelled = True
        
    def run(self):
        try:
            host = self.db_details.get("host")
            port = self.db_details.get("port")
            service = self.db_details.get("service")
            user = self.db_details.get("user")
            password = self.db_details.get("password")
            
            dsn = f"{host}:{port}/{service}"
            
            self.status.emit("Veritabanına bağlanılıyor...")
            
            connection = oracledb.connect(
                user=user,
                password=password,
                dsn=dsn
            )
            
            cursor = connection.cursor()
            self.status.emit("Sorgu çalıştırılıyor (Lütfen bekleyin)...")
            cursor.execute(self.query)
            
            # Fetch columns
            columns = [col[0] for col in cursor.description]
            
            start_time = time.time()
            total_rows_processed = 0
            
            is_excel = "Excel" in self.file_format
            
            if is_excel:
                self._export_excel(cursor, columns, start_time)
            else:
                self._export_csv(cursor, columns, start_time)
                
            cursor.close()
            connection.close()
            
            if self._is_cancelled:
                self.finished.emit(False, f"İşlem kullanıcı tarafından iptal edildi.\nToplam aktarılan: {total_rows_processed} satır.")
            else:
                self.finished.emit(True, f"Dışa aktarım başarıyla tamamlandı.\nToplam aktarılan: {total_rows_processed} satır.")
                
        except oracledb.DatabaseError as e:
            error, = e.args
            self.finished.emit(False, f"Oracle Hatası:\n{error.message}")
        except Exception as e:
            self.finished.emit(False, f"Hata Oluştu:\n{str(e)}")

    def _export_csv(self, cursor, columns, start_time):
        total_rows_processed = 0
        
        with open(self.file_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            
            while True:
                if self._is_cancelled:
                    break
                    
                rows = cursor.fetchmany(self.chunk_size)
                if not rows:
                    break
                    
                writer.writerows(rows)
                
                total_rows_processed += len(rows)
                self._update_progress(start_time, total_rows_processed)
            
    def _export_excel(self, cursor, columns, start_time):
        total_rows_processed = 0
        sheet_index = 1
        current_sheet_rows = 0
        MAX_EXCEL_ROWS = 1_048_500 # max 1,048,576
        
        # Use simple pandas DataFrame for chunk writing to xlsxwriter? 
        # Actually iter chunks with xlsxwriter directly is more memory efficient than pandas sometimes, but let's use xlsxwriter directly
        
        workbook = xlsxwriter.Workbook(self.file_path, {'constant_memory': True})
        worksheet = workbook.add_worksheet(f"Sheet{sheet_index}")
        
        # Write headers
        for col_num, data in enumerate(columns):
            worksheet.write(0, col_num, data)
            
        current_sheet_rows += 1
        
        while True:
            if self._is_cancelled:
                break
                
            rows = cursor.fetchmany(self.chunk_size)
            if not rows:
                break
                
            for row in rows:
                # Need a new sheet?
                if current_sheet_rows >= MAX_EXCEL_ROWS:
                    sheet_index += 1
                    worksheet = workbook.add_worksheet(f"Sheet{sheet_index}")
                    current_sheet_rows = 0
                    
                    # Write headers again on new sheet
                    for col_num, data in enumerate(columns):
                        worksheet.write(0, col_num, data)
                    current_sheet_rows += 1
                
                # Write data
                for col_num, data in enumerate(row):
                    worksheet.write(current_sheet_rows, col_num, data)
                
                current_sheet_rows += 1
                total_rows_processed += 1
                
                # Update progress every chunk or smaller interval if needed
                if total_rows_processed % (self.chunk_size // 10 or 1) == 0:
                    self._update_progress(start_time, total_rows_processed)
                    
            self._update_progress(start_time, total_rows_processed)

        workbook.close()

    def _update_progress(self, start_time, total_rows_processed):
        elapsed_seconds = time.time() - start_time
        if elapsed_seconds > 0:
            speed = total_rows_processed / elapsed_seconds
        else:
            speed = 0
            
        mins, secs = divmod(int(elapsed_seconds), 60)
        time_str = f"{mins:02d}:{secs:02d}"
        
        status_msg = f"İşlenen Satır: {total_rows_processed:,} | Hız: {int(speed):,} satır/sn | Geçen Süre: {time_str}"
        self.status.emit(status_msg)
        
        # Progress cannot be percentage since we don't know COUNT(*) usually.
        # So we just emit the number of rows processed.
        self.progress.emit(total_rows_processed)
