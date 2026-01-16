// import { useState } from "react";

// function App() {
//   const [file, setFile] = useState(null);
//   const [result, setResult] = useState(null);
//   const [loading, setLoading] = useState(false);

//   const parseResume = async () => {
//     if (!file) {
//       alert("Please select a file");
//       return;
//     }

//     setLoading(true);
//     const formData = new FormData();
//     formData.append("file", file);

//     try {
//       const res = await fetch("http://127.0.0.1:8000/parse-resume", {
//         method: "POST",
//         body: formData,
//       });

//       const data = await res.json();
//       setResult(data);
//     } catch (error) {
//       console.error("Error:", error);
//       alert("Error: " + error.message);
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div style={{ padding: "20px" }}>
//       <h2>Test Resume Parser</h2>
      
//       <input
//         type="file"
//         accept=".pdf,.docx"
//         onChange={(e) => {
//           setFile(e.target.files[0]);
//           setResult(null);
//         }}
//       />
      
//       <br /><br />
      
//       <button onClick={parseResume} disabled={loading}>
//         {loading ? "Parsing..." : "Parse Resume"}
//       </button>
      
//       {result && (
//         <div style={{ marginTop: "20px", border: "1px solid #ccc", padding: "20px" }}>
//           <h3>Results:</h3>
//           <pre style={{ whiteSpace: "pre-wrap", backgroundColor: "#f5f5f5", padding: "10px" }}>
//             {JSON.stringify(result, null, 2)}
//           </pre>
//         </div>
//       )}
//     </div>
//   );
// }

// export default App;

import { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const parseResume = async () => {
    if (!file) {
      alert("Please select a file");
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://127.0.0.1:8000/parse-resume", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setResult(data);
    } catch (error) {
      console.error("Error:", error);
      alert("Error: " + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Resume Parser</h2>
      
      <input
        type="file"
        accept=".pdf,.docx"
        onChange={(e) => {
          setFile(e.target.files[0]);
          setResult(null);
        }}
      />
      
      <br /><br />
      
      <button onClick={parseResume} disabled={loading}>
        {loading ? "Processing..." : "Parse Resume"}
      </button>
      
      {result && (
        <div style={{ marginTop: "20px" }}>
          <h3>Extracted Data:</h3>
          
          {/* Structured Display */}
          <div style={{ 
            backgroundColor: "#f5f5f5", 
            padding: "15px", 
            marginBottom: "20px",
            borderRadius: "5px"
          }}>
            <h4>Personal Details</h4>
            <div style={{ marginLeft: "20px" }}>
              <p><strong>Name:</strong> {result.personal?.name || "Not found"}</p>
              <p><strong>Email:</strong> {result.personal?.email || "Not found"}</p>
              <p><strong>Mobile:</strong> {result.personal?.mobile || "Not found"}</p>
            </div>
            
            <h4>Education</h4>
            {result.education?.length > 0 ? (
              <ul style={{ marginLeft: "20px" }}>
                {result.education.map((edu, idx) => (
                  <li key={idx}>
                    <strong>{edu.level}:</strong> {edu.domain || ""} 
                    {edu.institution && ` at ${edu.institution}`}
                    {edu.year && ` (${edu.year})`}
                  </li>
                ))}
              </ul>
            ) : (
              <p style={{ marginLeft: "20px" }}>No education found</p>
            )}
            
            <h4>Experience</h4>
            <div style={{ marginLeft: "20px" }}>
              <p><strong>Type:</strong> {result.experience?.type || "Not specified"}</p>
              <p><strong>Total Years:</strong> {result.experience?.total_years || "Not specified"}</p>
              {result.experience?.summary_experience && (
                <p><em>From summary: {result.experience.summary_experience} years</em></p>
              )}
              {result.experience?.calculated_experience && (
                <p><em>Calculated from dates: {result.experience.calculated_experience} years</em></p>
              )}
              
              {result.experience?.job_roles?.length > 0 && (
                <div>
                  <strong>Job Roles:</strong>
                  <ul>
                    {result.experience.job_roles.map((role, idx) => (
                      <li key={idx}>{role}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
            
            <h4>Publications</h4>
            <div style={{ marginLeft: "20px" }}>
              <p><strong>Books:</strong> {result.publications?.books || 0}</p>
              <p><strong>Conferences:</strong> {result.publications?.conferences || 0}</p>
              <p><strong>Workshops:</strong> {result.publications?.workshops || 0}</p>
            </div>
          </div>
          
          {/* Raw JSON */}
          <h4>Raw JSON Data:</h4>
          <pre style={{ 
            whiteSpace: "pre-wrap", 
            backgroundColor: "#f8f9fa", 
            padding: "15px",
            border: "1px solid #ddd",
            borderRadius: "5px",
            maxHeight: "400px",
            overflowY: "auto"
          }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}

export default App;