const express = require('express');
const mongoose = require('mongoose');
const { execFile } = require('child_process');
const multer = require('multer');
const upload = multer({ dest: 'uploads/' });
const cors = require('cors');
const app = express();
const PORT = 5000;

app.use(cors());
app.use(express.json());

mongoose.connect('mongodb+srv://murali1316:murali1316@cluster0.8ji869q.mongodb.net/?appName=Cluster0')
  .then(() => console.log("✅ MongoDB connection successful"))
  .catch((err) => console.error("❌ MongoDB connection failed", err));

// Upload route with logging
app.post('/upload-data', upload.single('file'), (req, res) => {
  const filePath = req.file?.path;
  const fileName = req.file?.originalname;

  if (!filePath) {
    console.error('❌ No file received');
    return res.status(400).json({ error: 'No file uploaded' });
  }

  console.log(`📁 Received file: ${fileName} at ${filePath}`);

  execFile('python', ['merge_data.py', filePath], (error, stdout, stderr) => {
    if (error) {
      console.error('❌ Python merge_data.py failed:', error);
      if (stderr) console.error('🐍 Python stderr:', stderr);
      return res.status(500).json({ error: 'Data merge failed' });
    }

    console.log('✅ Python stdout:', stdout);

    // Try to parse stdout (from Python) if it's a JSON string
    try {
      const result = JSON.parse(stdout);
      res.json({ message: result.message || 'File uploaded', rows: result.rows || 0 });
    } catch (e) {
      // fallback if just plain success
      res.json({ message: 'Data uploaded and merged successfully' });
    }
  });
});

// Forecast endpoint
app.get('/forecast', (req, res) => {
  const days = req.query.days || 30;
  const model = req.query.model || 'arima';

  console.log(`🔍 Running forecast model: ${model} for ${days} days`);

  execFile('python', ['forecast.py', model, days], (error, stdout, stderr) => {
    if (error) {
      console.error('❌ Forecast error:', error);
      if (stderr) console.error('🐍 Forecast stderr:', stderr);
      return res.status(500).json({ error: 'Forecasting failed' });
    }

    try {
      const result = JSON.parse(stdout);
      res.json(result);
    } catch (e) {
      console.error('❌ Failed to parse Python output:', stdout);
      res.status(500).json({ error: 'Invalid response from model' });
    }
  });
});

// ✅ Products endpoint — ADD THIS
app.get('/products', (req, res) => {
  const productList = ["Ramco Supergrade", "Ramco OPC 43", "Ramco PPC", "Ramco Sulphate Resisting"];
  res.json({ products: productList });
});


app.listen(PORT, () => {
  console.log(`🚀 Server running on port ${PORT}`);
});
