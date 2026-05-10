const express = require('express');
const mysql = require('mysql2');
const app = express();
const port = 3000;

const dbConfig = {
  host: process.env.DB_HOST || 'localhost', // 'db' si corre en Docker
  user: process.env.DB_USER || 'root',
  password: process.env.DB_PASSWORD || 'servipor1234',
  database: process.env.DB_DATABASE || 'servipor_db'
};

const connection = mysql.createConnection(dbConfig);

connection.connect((err) => {
  if (err) {
    console.error('Error connecting to database:', err);
    return;
  }
  console.log('Connected to database!');
});

app.get('/api/data', (req, res) => {
  connection.query('SELECT * FROM tu_tabla', (error, results) => {
    if (error) {
      console.error('Error querying database:', error);
      res.status(500).json({ error: 'Failed to fetch data' });
      return;
    }
    res.json(results);
  });
});

app.listen(port, () => {
  console.log(`Server listening at http://localhost:${port}`);
});