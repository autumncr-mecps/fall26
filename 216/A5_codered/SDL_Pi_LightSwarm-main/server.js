require('dotenv').config();
const { MongoClient } = require('mongodb');
const express = require('express');

const app = express();
const port = 3000;
const db_client = new MongoClient(process.env.MONGODB_URI);
const codered = db_client.db("UCI").collection("CodeRed");

// allow CORS
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  next();
});

app.get('/latest_records', async (req, res) => {
  let latest_log = await codered.find().sort({_id:-1}).limit(1).toArray();
  latest_log = latest_log[0];
  let records = await codered.find({ "log_id": latest_log.log_id }).sort({_id:-1}).limit(30).toArray();
  res.send(records);
});

// Start the server
app.listen(port, () => {
  console.log(`Example app listening at http://localhost:${port}`);
});

async function connect() {
  await db_client.connect();
  // get the most recent record
  let results = await codered.find().sort({_id:-1}).limit(1).toArray();
}

connect();
