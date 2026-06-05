"""
HTML → PDF Converter Web App
Deploy: Render.com (Docker)
Local:  python app.py → http://localhost:5000
"""

import os
import tempfile
from flask import Flask, request, send_file, render_template_string

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>HTML → PDF Converter</title>
  <style>
    *, *::before, *::after { margin:0; padding:0; box-sizing:border-box; }
    :root {
      --bg:#0A0907; --surface:#161310; --gold:#C9A84C; --gold-lt:#E8C97A;
      --gold-dim:#7A6228; --text:#F0EAD6; --muted:#7A7060; --dim:#4A4438;
      --border:rgba(201,168,76,0.15); --green:#4CAF7A; --red:#CF6679;
    }
    body {
      font-family:'Segoe UI',system-ui,sans-serif;
      background:var(--bg); color:var(--text);
      min-height:100vh; display:flex;
      flex-direction:column; align-items:center; justify-content:center; padding:2rem;
    }
    .card {
      background:var(--surface); border:1px solid var(--border);
      border-radius:12px; padding:3rem 2.5rem;
      width:100%; max-width:480px; text-align:center;
    }
    .logo { font-size:.7rem; font-weight:600; letter-spacing:.22em; text-transform:uppercase; color:var(--gold); margin-bottom:1.8rem; }
    h1 { font-size:1.7rem; font-weight:300; letter-spacing:-.01em; margin-bottom:.5rem; }
    .subtitle { font-size:.85rem; color:var(--muted); margin-bottom:2.5rem; font-weight:300; }
    .drop-zone {
      border:1.5px dashed var(--gold-dim); border-radius:10px;
      padding:2.5rem 1.5rem; cursor:pointer; transition:all .25s;
      position:relative; margin-bottom:1.5rem;
    }
    .drop-zone:hover, .drop-zone.dragover { border-color:var(--gold); background:rgba(201,168,76,.04); }
    .drop-zone input[type="file"] { position:absolute; inset:0; opacity:0; cursor:pointer; width:100%; height:100%; }
    .drop-icon { font-size:2.2rem; margin-bottom:.75rem; }
    .drop-label { font-size:.85rem; color:var(--muted); font-weight:300; }
    .drop-label span { color:var(--gold); font-weight:500; }
    .file-chosen { margin-top:.6rem; font-size:.78rem; color:var(--gold); font-weight:500; display:none; }
    .btn {
      width:100%; padding:.95rem; background:var(--gold); color:var(--bg);
      border:none; border-radius:7px; font-size:.78rem; font-weight:700;
      letter-spacing:.18em; text-transform:uppercase; cursor:pointer; transition:background .2s;
    }
    .btn:hover { background:var(--gold-lt); }
    .btn:disabled { background:var(--dim); color:var(--muted); cursor:not-allowed; }
    .progress-wrap { display:none; margin-top:1.5rem; text-align:center; }
    .spinner {
      width:32px; height:32px; border:2px solid var(--border);
      border-top-color:var(--gold); border-radius:50%;
      animation:spin .7s linear infinite; margin:0 auto .75rem;
    }
    @keyframes spin { to { transform:rotate(360deg); } }
    .progress-txt { font-size:.82rem; color:var(--muted); }
    .alert { border-radius:8px; padding:.85rem 1rem; font-size:.82rem; margin-top:1.2rem; display:none; }
    .alert-err { background:rgba(207,102,121,.12); color:var(--red);   border:1px solid rgba(207,102,121,.25); }
    .alert-ok  { background:rgba(76,175,122,.12);  color:var(--green); border:1px solid rgba(76,175,122,.25); }
    .note { margin-top:2rem; font-size:.72rem; color:var(--dim); line-height:1.6; }
  </style>
</head>
<body>
<div class="card">
  <p class="logo">&#9670; HTML to PDF</p>
  <h1>Convert HTML → PDF</h1>
  <p class="subtitle">Upload any HTML file and download it as a PDF instantly.</p>

  <form id="form" action="/convert" method="POST" enctype="multipart/form-data">
    <div class="drop-zone" id="drop-zone">
      <input type="file" name="html_file" id="file-input" accept=".html,.htm" required/>
      <div class="drop-icon">📄</div>
      <p class="drop-label">Drag & drop your <span>.html</span> file here<br>or <span>click to browse</span></p>
      <p class="file-chosen" id="file-chosen"></p>
    </div>
    <button class="btn" type="submit" id="submit-btn">Convert to PDF</button>
    <div class="progress-wrap" id="progress">
      <div class="spinner"></div>
      <p class="progress-txt">Converting… this takes a few seconds</p>
    </div>
    <div class="alert alert-err" id="err-box"></div>
    <div class="alert alert-ok"  id="ok-box"></div>
  </form>
  <p class="note">Files are converted in memory and deleted immediately after download.</p>
</div>
<script>
  const input=document.getElementById('file-input'),chosen=document.getElementById('file-chosen'),
        dz=document.getElementById('drop-zone'),form=document.getElementById('form'),
        btn=document.getElementById('submit-btn'),progress=document.getElementById('progress'),
        errBox=document.getElementById('err-box'),okBox=document.getElementById('ok-box');
  input.addEventListener('change',()=>{ if(input.files[0]){chosen.textContent='✓  '+input.files[0].name;chosen.style.display='block';} });
  ['dragover','dragenter'].forEach(e=>dz.addEventListener(e,ev=>{ev.preventDefault();dz.classList.add('dragover');}));
  ['dragleave','drop'].forEach(e=>dz.addEventListener(e,()=>dz.classList.remove('dragover')));
  form.addEventListener('submit',async(e)=>{
    e.preventDefault(); errBox.style.display='none'; okBox.style.display='none';
    if(!input.files[0]){errBox.textContent='Please choose an HTML file first.';errBox.style.display='block';return;}
    btn.disabled=true; progress.style.display='block';
    try{
      const res=await fetch('/convert',{method:'POST',body:new FormData(form)});
      if(!res.ok)throw new Error(await res.text()||'Conversion failed.');
      const blob=await res.blob(),url=URL.createObjectURL(blob),a=document.createElement('a');
      a.href=url; a.download=input.files[0].name.replace(/\.html?$/i,'')+'.pdf'; a.click();
      URL.revokeObjectURL(url);
      okBox.textContent='✓  PDF downloaded successfully!'; okBox.style.display='block';
    }catch(err){errBox.textContent='✗  '+err.message;errBox.style.display='block';}
    finally{btn.disabled=false;progress.style.display='none';}
  });
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/convert", methods=["POST"])
def convert():
    if "html_file" not in request.files:
        return "No file uploaded.", 400

    f = request.files["html_file"]
    if not f.filename or not f.filename.lower().endswith((".html", ".htm")):
        return "Please upload a valid .html file.", 400

    tmp_dir   = tempfile.mkdtemp()
    html_path = os.path.join(tmp_dir, "input.html")
    pdf_path  = os.path.join(tmp_dir, "output.pdf")

    f.save(html_path)

    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox", "--disable-setuid-sandbox"])
            page    = browser.new_page()
            page.goto(f"file:///{html_path.replace(os.sep, '/')}")
            page.wait_for_timeout(2000)
            page.pdf(
                path=pdf_path,
                format="A4",
                print_background=True,
                margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
            )
            browser.close()
    except Exception as e:
        return f"Conversion error: {str(e)}", 500

    return send_file(
        pdf_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f.filename.rsplit(".", 1)[0] + ".pdf",
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n  HTML → PDF Converter running at http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=False)
