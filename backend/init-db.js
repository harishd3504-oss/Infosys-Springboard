import pg from 'pg';
import fs from 'fs';
import path from 'path';

const { Client } = pg;

const initDb = async () => {
  // Connect to default postgres db to create the new one
  const client = new Client({
    connectionString: 'postgresql://postgres:Hari123%40@localhost:5432/postgres'
  });

  try {
    await client.connect();
    
    // Check if db exists
    const res = await client.query("SELECT 1 FROM pg_database WHERE datname='literacy_assistant'");
    if (res.rowCount === 0) {
      await client.query('CREATE DATABASE literacy_assistant');
      console.log('Database literacy_assistant created.');
    } else {
      console.log('Database literacy_assistant already exists.');
    }
  } catch (err) {
    console.error('Error creating database:', err);
  } finally {
    await client.end();
  }

  // Connect to the new database to run schema and seed
  const appClient = new Client({
    connectionString: 'postgresql://postgres:Hari123%40@localhost:5432/literacy_assistant'
  });

  try {
    await appClient.connect();

    // Read SQL files
    const schemaSql = fs.readFileSync(path.join('..', 'database', 'schema.sql'), 'utf8');
    const seedSql = fs.readFileSync(path.join('..', 'database', 'seed.sql'), 'utf8');

    console.log('Running schema.sql...');
    await appClient.query(schemaSql);
    
    console.log('Running seed.sql...');
    await appClient.query(seedSql);

    console.log('Database initialization successful!');
  } catch (err) {
    console.error('Error initializing database:', err);
  } finally {
    await appClient.end();
  }
};

initDb();
