import { useState, useRef, useEffect } from 'react'
import { UploadCloud, FileAudio, PlayCircle, Download } from 'lucide-react'
import axios from 'axios'
import './App.css'
import { CTASection } from '@/components/blocks/cta-with-rectangle'
import { Button } from '@/components/ui/button'

function App() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [loadingMsg, setLoadingMsg] = useState('')
  const [chapters, setChapters] = useState([])
  const [audioUrl, setAudioUrl] = useState(null)
  const fileInputRef = useRef(null)

  // Force dark mode for the aesthetic
  useEffect(() => {
    document.documentElement.classList.add('dark');
  }, [])

  const handleFileDrop = (e) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processFile(e.dataTransfer.files[0])
    }
  }

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      processFile(e.target.files[0])
    }
  }

  const processFile = async (selectedFile) => {
    if (!selectedFile.name.endsWith('.pdf')) {
      alert('Please upload a PDF file')
      return
    }
    setFile(selectedFile)
    setLoading(true)
    setLoadingMsg('Extracting text and AI detecting chapters...')
    
    const formData = new FormData()
    formData.append('file', selectedFile)

    try {
      const response = await axios.post('http://localhost:8000/upload', formData)
      setChapters(response.data.chapters)
    } catch (err) {
      alert('Failed to process PDF: ' + (err.response?.data?.detail || err.message))
    } finally {
      setLoading(false)
    }
  }

  const handleGenerate = async () => {
    setLoading(true)
    setLoadingMsg('Generating Neural Voices & mixing background music...')
    
    const formData = new FormData()
    formData.append('chapters', JSON.stringify(chapters))

    try {
      const response = await axios.post('http://localhost:8000/generate', formData)
      setAudioUrl(response.data.download_url)
    } catch (err) {
      alert('Failed to generate audiobook: ' + (err.response?.data?.detail || err.message))
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-[#0f1115] flex flex-col items-center justify-center p-4">
      <CTASection
        badge={{ text: "AI Audiobook Gen" }}
        title="Create Audiobooks Instantly"
        description="Leverage the power of Neural AI voices and Google Gemini to detect chapters and synthesize professional audiobooks from any PDF."
        withGlow={true}
      >
        <div className="bg-[#1a1d24]/80 backdrop-blur-xl border border-white/5 rounded-3xl p-10 shadow-2xl relative w-full overflow-hidden">
          
          {/* UPLOAD STATE */}
          {!loading && chapters.length === 0 && !audioUrl && (
            <div 
              className="flex flex-col items-center justify-center gap-5 cursor-pointer hover:bg-white/5 transition-all p-12 rounded-2xl border-2 border-dashed border-white/10"
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleFileDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <input 
                type="file" 
                accept=".pdf" 
                hidden 
                ref={fileInputRef} 
                onChange={handleFileSelect} 
              />
              <div className="w-16 h-16 rounded-full bg-brand/10 flex items-center justify-center text-brand mb-2">
                <UploadCloud size={32} />
              </div>
              <div>
                <h3 className="text-xl font-medium text-white mb-2">Drag & Drop your PDF Book</h3>
                <p className="text-muted-foreground text-sm">or click to browse files</p>
              </div>
              <Button variant="default" className="mt-4 bg-[#3b82f6] hover:bg-[#2563eb] text-white rounded-xl px-8">
                Select File
              </Button>
            </div>
          )}

          {/* LOADING STATE */}
          {loading && (
            <div className="flex flex-col items-center justify-center gap-6 py-16">
              <div className="w-14 h-14 border-4 border-white/10 border-t-brand rounded-full animate-spin"></div>
              <div className="text-center">
                <h3 className="text-xl font-medium text-white">{loadingMsg}</h3>
                <p className="text-muted-foreground mt-3 text-sm">This may take a minute...</p>
              </div>
            </div>
          )}

          {/* CHAPTERS DETECTED STATE */}
          {!loading && chapters.length > 0 && !audioUrl && (
            <div className="flex flex-col gap-6 text-left animate-in fade-in slide-in-from-bottom-4 duration-500">
              <div className="flex justify-between items-end border-b border-white/10 pb-5">
                <div>
                  <h3 className="text-2xl font-semibold text-white">Chapters Detected</h3>
                  <p className="text-muted-foreground text-sm mt-2">Found {chapters.length} chapters ready for synthesis.</p>
                </div>
                <Button onClick={handleGenerate} size="lg" className="gap-2 bg-brand text-black hover:bg-brand/90 font-semibold rounded-xl">
                  <PlayCircle size={20} />
                  Start Generating
                </Button>
              </div>
              <div className="max-h-72 overflow-y-auto pr-4 flex flex-col gap-3 custom-scrollbar">
                {chapters.map((ch, idx) => (
                  <div key={idx} className="bg-black/30 p-5 rounded-xl border border-white/5 hover:border-brand/30 transition-colors">
                    <h4 className="font-medium text-brand mb-2 text-lg">{ch.title}</h4>
                    <p className="text-sm text-muted-foreground leading-relaxed line-clamp-3">{ch.content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* DOWNLOAD STATE */}
          {!loading && audioUrl && (
            <div className="flex flex-col items-center justify-center gap-6 py-12 text-center animate-in zoom-in duration-500">
              <div className="w-24 h-24 bg-green-500/10 text-green-400 rounded-full flex items-center justify-center border border-green-500/20">
                <FileAudio size={48} />
              </div>
              <div>
                <h2 className="text-3xl font-bold text-white mb-3">Audiobook Ready!</h2>
                <p className="text-muted-foreground">Your mixed ambient audiobook has been generated successfully.</p>
              </div>
              <Button asChild size="lg" className="bg-green-600 hover:bg-green-500 text-white mt-4 gap-2 rounded-xl px-8 h-12">
                <a href={audioUrl} download>
                  <Download size={20} />
                  Download MP3
                </a>
              </Button>
            </div>
          )}

        </div>
      </CTASection>
    </main>
  )
}

export default App
