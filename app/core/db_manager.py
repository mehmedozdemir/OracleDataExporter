import oracledb
import inspect

class DBManager:
    """Manages Oracle database connections and provides a testing mechanism."""
    
    @staticmethod
    def test_connection(host, port, service_name, username, password):
        """Tests an Oracle connection with thin mode."""
        try:
            # Enable thin mode if not already (Thin mode is default in modern oracledb, but good to be explicit/ensure no thick dependencies)
            oracledb.init_oracle_client = inspect.unwrap(oracledb.init_oracle_client) # Just a placeholder bypass if they had thick mode

            dsn = f"{host}:{port}/{service_name}"
            print(f"Testing connection to {dsn}...")
            
            # Connect
            connection = oracledb.connect(
                user=username,
                password=password,
                dsn=dsn
            )
            
            # Connection successful, close immediately
            version = connection.version
            connection.close()
            return True, f"Bağlantı Başarılı!\nOracle Sürümü: {version}"
            
        except oracledb.DatabaseError as e:
            error, = e.args
            return False, f"Veritabanı Hatası: {error.message}"
        except Exception as e:
            return False, f"Beklenmeyen Hata: {str(e)}"
