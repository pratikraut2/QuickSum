import React, { useState } from "react";

function App() {
  const [text, setText] = useState('');
  const [pdf, setPdf] = useState(null);
  const [reviews, setReviews] = useState('');
  const [summary, setSummary] = useState('');
  const [loading, setLoading] = useState(false);

  const handleTextSummarize = async (e) => {
    e.preventDefault();
    setLoading(true);
    setSummary(''); // Clear previous summary
    try {
      const response = await fetch("http://localhost:8000/api/summarize/text/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: `HTTP ${response.status}: ${response.statusText}` }));
        setSummary('Error: ' + (errorData.error || 'Unknown error'));
        setLoading(false);
        return;
      }
      
      const data = await response.json();
      setSummary(data.summary || 'Error: ' + (data.error || 'No summary returned'));
    } catch (error) {
      setSummary('Error: ' + (error.message || 'Failed to connect to server. Make sure Django is running.'));
    } finally {
      setLoading(false);
    }
  };

  const handlePdfSummarize = async (e) => {
    e.preventDefault();
    setLoading(true);
    setSummary(''); // Clear previous summary
    try {
      const formData = new FormData();
      formData.append("pdf", pdf);
      const response = await fetch("http://localhost:8000/api/summarize/pdf/", {
        method: "POST",
        body: formData,
      });
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: `HTTP ${response.status}: ${response.statusText}` }));
        setSummary('Error: ' + (errorData.error || 'Unknown error'));
        setLoading(false);
        return;
      }
      
      const data = await response.json();
      setSummary(data.summary || 'Error: ' + (data.error || 'No summary returned'));
    } catch (error) {
      setSummary('Error: ' + (error.message || 'Failed to connect to server. Make sure Django is running.'));
    } finally {
      setLoading(false);
    }
  };

  const handleReviewSummarize = async (e) => {
    e.preventDefault();
    setLoading(true);
    setSummary(''); // Clear previous summary
    try {
      const response = await fetch("http://localhost:8000/api/summarize/reviews/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reviews: reviews.split(/\n+/) }),
      });
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: `HTTP ${response.status}: ${response.statusText}` }));
        setSummary('Error: ' + (errorData.error || 'Unknown error'));
        setLoading(false);
        return;
      }
      
      const data = await response.json();
      setSummary(data.summary || 'Error: ' + (data.error || 'No summary returned'));
    } catch (error) {
      setSummary('Error: ' + (error.message || 'Failed to connect to server. Make sure Django is running.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center py-10">
      <div className="w-full max-w-2xl bg-white rounded-xl drop-shadow-md px-7 py-8 flex flex-col gap-9">
        <h1 className="text-3xl font-bold mb-2 text-blue-700 text-center tracking-tight">AI Summarizer</h1>
        <form onSubmit={handleTextSummarize} className="flex flex-col gap-2">
          <h2 className="text-lg font-semibold text-blue-900 mb-1">Summarize Text</h2>
          <textarea
            value={text}
            rows={4}
            onChange={e => setText(e.target.value)}
            placeholder="Paste or type text here"
            className="w-full p-3 border border-blue-200 rounded-lg focus:outline-blue-400 focus:ring-1 focus:ring-blue-300 bg-blue-50 placeholder:text-gray-400"
          />
          <button type="submit" disabled={loading} className="mt-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-70 w-48 mx-auto">
            Summarize Text
          </button>
        </form>

        <form onSubmit={handlePdfSummarize} className="flex flex-col gap-2">
          <h2 className="text-lg font-semibold text-blue-900 mb-1">Summarize PDF</h2>
          <input
            type="file"
            accept=".pdf"
            onChange={e => setPdf(e.target.files[0])}
            className="file:border file:border-blue-200 file:bg-blue-100 file:p-2 rounded-lg"
          />
          <button type="submit" disabled={loading || !pdf} className="mt-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-70 w-48 mx-auto">
            Summarize PDF
          </button>
        </form>

        <form onSubmit={handleReviewSummarize} className="flex flex-col gap-2">
          <h2 className="text-lg font-semibold text-blue-900 mb-1">Summarize Product Reviews</h2>
          <textarea
            value={reviews}
            rows={4}
            onChange={e => setReviews(e.target.value)}
            placeholder="Paste each review on a new line"
            className="w-full p-3 border border-blue-200 rounded-lg focus:outline-blue-400 focus:ring-1 focus:ring-blue-300 bg-blue-50 placeholder:text-gray-400"
          />
          <button type="submit" disabled={loading} className="mt-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-70 w-48 mx-auto">
            Summarize Reviews
          </button>
        </form>

        {loading && <p className="text-blue-700 text-center">Loading summary...</p>}
        {summary && (
          <div className="mt-3">
            <h2 className="text-lg font-semibold mb-2 text-green-900">Summary</h2>
            <div className="summary-box whitespace-pre-wrap border border-green-200 rounded-lg p-4 bg-green-50 text-green-800 shadow-sm">
              {summary}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
