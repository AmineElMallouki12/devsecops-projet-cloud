CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL
);
INSERT INTO users (name, email) VALUES
  ('amine', 'amine@example.com'),
  ('khawla', 'khawla@example.com'),
  ('admin', 'admin@example.com');
