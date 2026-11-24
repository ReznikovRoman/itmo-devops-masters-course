-- app_migrate владеет таблицами и выполняет DDL (миграции).
-- app_runtime - роль самого приложения в проде: только CRUD, не владелец.

DO $$
BEGIN
   IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_runtime') THEN
      EXECUTE 'DROP OWNED BY app_runtime CASCADE';
   END IF;
   IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_migrate') THEN
      EXECUTE 'DROP OWNED BY app_migrate CASCADE';
   END IF;
END $$;

DROP TABLE IF EXISTS accounts;
DROP ROLE IF EXISTS app_runtime;
DROP ROLE IF EXISTS app_migrate;

DROP TABLE IF EXISTS accounts CASCADE;
DROP ROLE IF EXISTS app_runtime;
DROP ROLE IF EXISTS app_migrate;

CREATE ROLE app_migrate LOGIN PASSWORD 'migrate_pw';
CREATE ROLE app_runtime LOGIN PASSWORD 'runtime_pw';

CREATE TABLE accounts (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL
);

ALTER TABLE accounts OWNER TO app_migrate;

GRANT USAGE ON SCHEMA public TO app_runtime, app_migrate;
GRANT SELECT, INSERT, UPDATE, DELETE ON accounts TO app_runtime;
GRANT USAGE, SELECT ON SEQUENCE accounts_id_seq TO app_runtime;
