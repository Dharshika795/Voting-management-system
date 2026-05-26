CREATE DATABASE IF NOT EXISTS myvote_db;
CREATE USER IF NOT EXISTS 'myvote_user'@'127.0.0.1' IDENTIFIED BY 'admin';
GRANT ALL PRIVILEGES ON myvote_db.* TO 'myvote_user'@'127.0.0.1';

CREATE USER IF NOT EXISTS 'myvote_user'@'localhost' IDENTIFIED BY 'admin';
GRANT ALL PRIVILEGES ON myvote_db.* TO 'myvote_user'@'localhost';

FLUSH PRIVILEGES;
