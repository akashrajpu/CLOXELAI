import React, { useState, useEffect, useMemo, useRef } from 'react';
import Auth from './Auth';
import YouTubeIntegration from './YouTubeIntegration';
import ClientWebGLRenderer from './components/ClientWebGLRenderer';
import { Smartphone, Monitor, Zap, Film, Settings, Sparkles, Clock, Palette, Mic, Music, Layout, Hash, Dices, Clapperboard, MonitorPlay, User, Sun, Scroll, Circle, Ban, Rocket, Box, Square, Tv, Compass, Upload, Activity, Heart, HeartCrack, Moon, Flame, Layers, Search } from 'lucide-react';
import { PHONK_VISUALIZER_CATEGORIES, PHONK_VISUALIZER_PRESETS, MOOD_VISUALIZER_INFO } from './phonkVisualizers';

const API_BASE = window.location.hostname === 'localhost' ? 'http://localhost:8000' : '';

const STANDARD_CATEGORIES = [
  '🎲 Random / All Categories',
  '🤖 AI & Technology',
  '🌌 Space & Astronomy',
  '🦁 Nature & Wildlife',
  '🏛️ History & Ancient Mysteries',
  '💰 Wealth & Finance',
  '🏋️ Fitness & Health',
  '🎨 Cartoon & Animation',
  '👻 Horror & Paranormal',
  '🎮 Gaming & Esports',
  '🍕 Food & Cooking',
  '🔥 Motivation & Success',
  '🎬 Movie Recaps & Reviews',
  '💡 Life Hacks & Science Facts',
  '🧠 Philosophy & Psychology',
  '💼 Business & Startups',
  '🕵️ True Crime & Mystery',
  '📱 Tech Gadgets & Unboxing',
  '🔱 Mythology & Legends',
  '✈️ Travel & Adventure',
  '🚗 Luxury Cars & Supercars',
  '⚽ Sports & Athletics',
  '👗 Fashion & Lifestyle',
  '🎶 Music & Pop Culture',
  '🧪 Physics & Chemistry Wonders',
  '🐶 Pets & Animals',
  '🧘 Meditation & Mindfulness',
  '📖 Book Summaries & Literature',
  '🚀 Future Tech & Sci-Fi',
  '🌐 World News & Geopolitics',
  '🛠️ DIY & Crafts',
  '✍️ Custom Category (Type Below)'
];

const ULTRA_CATEGORIES = [
  '🎬 3D Cartoon Blender New',
  '🎬 Blender Song Video',
  '🎵 Song Video',
  '✨ After Effect Video',
  '🎨 Color Anime (After Effects)',
  '📜 Documentary (After Effects)',
  '🎞️ Motion After Effects',
  '🎬 After Effect Video Editor',
  ...STANDARD_CATEGORIES
];

const CATEGORIES = [
  '✨ After Effect Video',
  '🎨 Color Anime (After Effects)',
  '📜 Documentary (After Effects)',
  '🎞️ Motion After Effects',
  ...STANDARD_CATEGORIES
];

export const formatUserFriendlyError = (rawError) => {
  if (!rawError) {
    return {
      title: "Video Generation Interrupted",
      reason: "An unexpected issue stopped video rendering before all scenes could finish.",
      action: "Please click Retry Video Generation to re-run your video."
    };
  }

  const err = String(rawError).trim();
  const lower = err.toLowerCase();

  // 0. User Cancelled Job
  if (lower.includes("cancelled") || lower.includes("canceled")) {
    return {
      title: "Video Generation Cancelled",
      reason: "You stopped this video rendering. Resources have been freed and the pipeline is clean.",
      action: "You can start generating a new video whenever you are ready."
    };
  }

  // 1. Server Restart / Disconnect
  if (
    lower.includes("server_restarted") ||
    lower.includes("restart") ||
    lower.includes("reboot") ||
    lower.includes("broken pipe") ||
    lower.includes("connection reset") ||
    lower.includes("econnreset") ||
    lower.includes("status notice") ||
    lower.includes("not found on the server")
  ) {
    return {
      title: "Server Restart Detected",
      reason: "The rendering server was restarted or updated while your video was being processed. The previous task was safely stopped.",
      action: "Please click Retry Video Generation to start rendering on the fresh server instance."
    };
  }

  // 2. Network connectivity / Lost connection
  if (
    lower.includes("failed to fetch") ||
    lower.includes("networkerror") ||
    lower.includes("network error") ||
    lower.includes("econnrefused") ||
    lower.includes("unreachable") ||
    lower.includes("502") ||
    lower.includes("503") ||
    lower.includes("504") ||
    lower.includes("bad gateway") ||
    lower.includes("service unavailable")
  ) {
    return {
      title: "Connection Lost to Server",
      reason: "The dashboard temporarily lost communication with the rendering server. The server may be restarting or experiencing momentary network latency.",
      action: "Please verify your internet connection and click Retry Video Generation."
    };
  }

  // 3. System Memory / High Resource Cap
  if (
    lower.includes("memory") ||
    lower.includes("oom") ||
    lower.includes("killed") ||
    lower.includes("allocation") ||
    lower.includes("512mb") ||
    lower.includes("out of memory")
  ) {
    return {
      title: "High System Load / Memory Cap",
      reason: "The server reached temporary memory capacity while stitching high-resolution video frames and 3D graphics.",
      action: "Background memory has been recycled. Please click Retry Video Generation."
    };
  }

  // 4. Video Rendering / FFmpeg / Stream / Overlay Error
  if (
    lower.includes("filtergraph") ||
    lower.includes("overlay") ||
    lower.includes("stream") ||
    lower.includes("ffmpeg") ||
    lower.includes("encoder") ||
    lower.includes("invalid argument") ||
    lower.includes("matches no stream") ||
    lower.includes("muxing") ||
    lower.includes("lavc") ||
    lower.includes("exit code 1")
  ) {
    return {
      title: "Video Rendering Engine Notice",
      reason: "The video composition engine encountered an unexpected stream timing or codec alignment issue while rendering visual scenes.",
      action: "Please click Retry Video Generation to re-render with fresh timeline synchronization."
    };
  }

  // 5. Visual Asset / Stock Photo / Video Download Failure
  if (
    lower.includes("gallery-dl") ||
    lower.includes("pinterest") ||
    lower.includes("pexels") ||
    lower.includes("timed out") ||
    lower.includes("timeout") ||
    lower.includes("download") ||
    lower.includes("no scenes ready") ||
    lower.includes("asset") ||
    lower.includes("image_fetcher")
  ) {
    return {
      title: "Media Asset Retrieval Delay",
      reason: "Could not retrieve all high-definition animations or background clips within the network download time limit.",
      action: "Please click Retry Video Generation to fetch fresh visual assets, or slightly refine your topic keywords."
    };
  }

  // 6. Voice / Speech / TTS Error
  if (
    lower.includes("voice") ||
    lower.includes("tts") ||
    lower.includes("edge_tts") ||
    lower.includes("gtts") ||
    lower.includes("speech") ||
    lower.includes("audio synthesis") ||
    lower.includes("audio_full")
  ) {
    return {
      title: "Voice Narration Service Delay",
      reason: "The AI voiceover synthesis service timed out or was temporarily unavailable while generating narration audio.",
      action: "Please click Retry Video Generation, or choose an alternative voice from the voice dropdown."
    };
  }

  // 7. AI Script / LLM Error
  if (
    lower.includes("script") ||
    lower.includes("gemini") ||
    lower.includes("groq") ||
    lower.includes("openai") ||
    lower.includes("rate limit") ||
    lower.includes("quota") ||
    lower.includes("429")
  ) {
    return {
      title: "AI Script Generator Busy",
      reason: "The AI scriptwriter encountered a momentary rate limit or service delay while drafting scene storylines.",
      action: "Please wait a moment and click Retry Video Generation."
    };
  }

  // 8. Audio Mixing / Background Music Error
  if (
    lower.includes("music") ||
    lower.includes("audio sync") ||
    lower.includes("mix") ||
    lower.includes("sound") ||
    lower.includes("mp3") ||
    lower.includes("wav")
  ) {
    return {
      title: "Audio Mastering Notice",
      reason: "An error occurred while layering and synchronizing the background music track with the spoken narration.",
      action: "Please click Retry Video Generation or select an alternative background music track."
    };
  }

  // 9. Cloudinary / CDN Upload Error
  if (
    lower.includes("cloudinary") ||
    lower.includes("upload") ||
    lower.includes("cdn")
  ) {
    return {
      title: "Cloud Delivery Notice",
      reason: "Your video rendered successfully on the server, but transferring the final video to Cloud CDN encountered a network delay.",
      action: "Please click Retry Video Generation to re-upload your finished video."
    };
  }

  // 10. General Clean Fallback
  return {
    title: "Video Generation Interrupted",
    reason: "An unexpected issue interrupted the video generation pipeline before rendering completed.",
    action: "Please click Retry Video Generation to generate your video again."
  };
};

function CustomSelect({ value, onChange, options, theme }) {
  const [isOpen, setIsOpen] = useState(false);
  const isPastel = theme ? (theme === 'pastel') : (typeof document !== 'undefined' && document.body.classList.contains('theme-pastel'));

  const selectedOption = options.find(opt => (typeof opt === 'object' ? opt.value : opt) === value);
  const selectedLabel = selectedOption 
    ? (typeof selectedOption === 'object' ? selectedOption.label : selectedOption) 
    : value;
  const selectedFontFamily = selectedOption && typeof selectedOption === 'object' ? selectedOption.fontFamily : undefined;

  return (
    <div className="custom-select-container" style={{ position: 'relative', width: '100%' }}>
      <div 
        className="custom-select-trigger" 
        onClick={() => setIsOpen(!isOpen)}
        style={{
          width: '100%',
          padding: '0.85rem 1.1rem',
          background: isPastel 
            ? (isOpen ? 'rgba(255, 255, 255, 0.98)' : 'rgba(255, 255, 255, 0.94)') 
            : (isOpen ? 'rgba(24, 18, 55, 0.95)' : 'rgba(15, 23, 42, 0.7)'),
          border: isPastel 
            ? '2px solid #9333ea' 
            : (isOpen ? '2px solid #c084fc' : '2px solid rgba(168, 85, 247, 0.4)'),
          borderRadius: '20px',
          color: isPastel ? '#1e1b4b' : '#ffffff',
          fontSize: '0.95rem',
          fontWeight: '700',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          cursor: 'pointer',
          boxShadow: isPastel 
            ? '0 4px 15px rgba(147, 51, 234, 0.12)' 
            : (isOpen ? '0 0 0 3px rgba(192, 132, 252, 0.35), 0 8px 25px rgba(0,0,0,0.5)' : 'inset 0 2px 4px rgba(0,0,0,0.3)'),
          transition: 'all 0.25s cubic-bezier(0.4, 0, 0.2, 1)'
        }}
      >
        <span style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: 0, flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontFamily: selectedFontFamily || 'inherit' }}>
          {selectedLabel}
        </span>
        <span style={{ flexShrink: 0, marginLeft: '8px', transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.25s ease', color: isPastel ? '#7e22ce' : '#c084fc', fontSize: '0.8rem', fontWeight: 'bold' }}>
          ▼
        </span>
      </div>

      {isOpen && (
        <>
          <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, zIndex: 998 }} onClick={() => setIsOpen(false)} />
          <div 
            className="custom-select-dropdown"
            style={{
              position: 'absolute',
              top: 'calc(100% + 6px)',
              left: 0,
              width: '100%',
              maxHeight: '260px',
              overflowY: 'auto',
              background: isPastel ? 'rgba(255, 255, 255, 0.98)' : 'rgba(19, 13, 42, 0.96)',
              backdropFilter: 'blur(20px)',
              WebkitBackdropFilter: 'blur(20px)',
              border: isPastel ? '2px solid #9333ea' : '2px solid rgba(168, 85, 247, 0.45)',
              borderRadius: '20px',
              boxShadow: isPastel ? '0 15px 40px rgba(147, 51, 234, 0.2)' : '0 15px 40px rgba(0, 0, 0, 0.7), 0 0 20px rgba(168, 85, 247, 0.25)',
              zIndex: 999,
              padding: '6px'
            }}
          >
            {options.map((opt, idx) => {
              const optValue = typeof opt === 'object' ? opt.value : opt;
              const optLabel = typeof opt === 'object' ? opt.label : opt;
              const optFontFamily = typeof opt === 'object' ? opt.fontFamily : undefined;
              const isSelected = optValue === value;

              return (
                <div 
                  key={idx}
                  onClick={() => {
                    onChange(optValue);
                    setIsOpen(false);
                  }}
                  style={{
                    padding: '10px 14px',
                    borderRadius: '12px',
                    margin: '2px 0',
                    cursor: 'pointer',
                    fontSize: '1rem',
                    fontWeight: isSelected ? '800' : '600',
                    fontFamily: optFontFamily || 'inherit',
                    color: isSelected 
                      ? (isPastel ? '#581c87' : '#ffffff') 
                      : (isPastel ? '#334155' : '#cbd5e1'),
                    background: isSelected 
                      ? (isPastel ? 'linear-gradient(135deg, rgba(168, 85, 247, 0.25) 0%, rgba(217, 70, 239, 0.2) 100%)' : 'linear-gradient(135deg, rgba(168, 85, 247, 0.4) 0%, rgba(6, 182, 212, 0.3) 100%)') 
                      : 'transparent',
                    border: isSelected ? (isPastel ? '1px solid #c084fc' : '1px solid rgba(192, 132, 252, 0.4)') : '1px solid transparent',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    transition: 'all 0.15s ease'
                  }}
                  onMouseEnter={(e) => {
                    if (!isSelected) {
                      e.currentTarget.style.background = isPastel ? 'rgba(168, 85, 247, 0.12)' : 'rgba(255, 255, 255, 0.08)';
                      e.currentTarget.style.color = isPastel ? '#1e1b4b' : '#ffffff';
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!isSelected) {
                      e.currentTarget.style.background = 'transparent';
                      e.currentTarget.style.color = isPastel ? '#334155' : '#cbd5e1';
                    }
                  }}
                >
                  <span style={{ fontFamily: optFontFamily || 'inherit' }}>{optLabel}</span>
                  {isSelected && <span style={{ color: isPastel ? '#7e22ce' : '#c084fc', fontWeight: 'bold' }}>✓</span>}
                </div>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}

const TOUR_STEPS = [
  {
    targetId: 'tour-video-type',
    title: '1. Select Video Format',
    badge: 'Step 1 • Format Selection',
    description: 'Choose your desired aspect ratio: vertical YouTube Shorts / Reels (9:16), long-form Documentary videos (16:9), or Ultra Cinematic AI scenes.',
    icon: '🎬'
  },
  {
    targetId: 'tour-duration-category',
    title: '2. Duration & Category Selection',
    badge: 'Step 2 • Length & Niche',
    description: 'Set your video length (from 10 seconds up to 5 minutes) and choose from 30+ viral niches like AI, Space Exploration, History, Motivation, or Cartoons.',
    icon: '⏱️'
  },
  {
    targetId: 'tour-topic-script',
    title: '3. Topic & Auto Script Generation',
    badge: 'Step 3 • AI Scriptwriting',
    description: 'Enter your video topic (e.g., "Secrets of Deep Space") and click "✨ Auto-Generate Script". The AI will craft viral dialogues and visual keywords automatically!',
    icon: '✨'
  },
  {
    targetId: 'tour-scenes-editor',
    title: '4. Scene & Keyword Editor',
    badge: 'Step 4 • Scenes & Storyboard',
    description: 'Review each AI-crafted scene. You can easily customize the narration text, voice cues, and visual asset search keywords to fit your creative vision.',
    icon: '📝'
  },
  {
    targetId: 'tour-video-settings',
    title: '5. Video Settings & Styles',
    badge: 'Step 5 • Audio & Visuals',
    description: 'Customize video aspect ratio, cinematic color filters, natural AI voiceovers (Male/Female), animated font styles, and background music.',
    icon: '⚙️'
  },
  {
    targetId: 'tour-generate-btn',
    title: '6. 🚀 Final Video Generate & Export',
    badge: 'Step 6 • Render Engine',
    description: 'Once you finalize your settings, click this button! The Cloxel Engine fetches dual HD assets, syncs voiceover with animated subtitles, and renders your full video.',
    icon: '🚀'
  },
  {
    targetId: 'tour-header-actions',
    title: '7. 👑 Pro Membership & YouTube Auto-Publish',
    badge: 'Step 7 • Pro Automation',
    description: 'Upgrade your plan to unlock higher daily video limits, and connect your YouTube Channel via the ☰ menu to enable 100% automated daily video publishing!',
    icon: '👑'
  }
];

const SCHEDULE_TOUR_STEPS = [
  {
    targetId: 'tour-sched-status',
    title: '1. Membership Plan & Daily Quota',
    badge: 'Step 1 • Plan Quota',
    description: 'Track your current subscription tier, daily video quota (Shorts & Long videos), and remaining stacked plan videos scheduled to be published on YouTube.',
    icon: '👑'
  },
  {
    targetId: 'tour-sched-engines',
    title: '2. Live Automation Engines',
    badge: 'Step 2 • Engine Status',
    description: 'Monitor real-time status of your 9:16 Short Reels Engine, 16:9 Long Video Engine, and Ultra 3D Motion Engine with exact daily publishing schedules.',
    icon: '⚡'
  },
  {
    targetId: 'tour-sched-toggle',
    title: '3. Enable Daily Cloud Automation',
    badge: 'Step 3 • Master Switch',
    description: 'Check this box to turn on full autopilot mode. The Cloxel Cloud worker will wake up at your scheduled times, generate videos, and publish them to YouTube automatically.',
    icon: '🤖'
  },
  {
    targetId: 'tour-sched-settings',
    title: '4. Timing, Niches & AI Topics',
    badge: 'Step 4 • Topic Configuration',
    description: 'Set your preferred daily publishing time (e.g., 10:00 AM) and select your niche. Enable "Auto-Topic" so Cloxel AI dynamically generates fresh viral topics every day.',
    icon: '⏱️'
  },
  {
    targetId: 'tour-sched-actions',
    title: '5. Deploy & Activate Engine',
    badge: 'Step 5 • Launch Autopilot',
    description: 'Click "Start Auto-Publishing Engine" to save your schedule to the cloud. Your connected YouTube channel will now receive daily videos without any manual intervention!',
    icon: '🚀'
  }
];

function App() {
  const [userId, setUserId] = useState(() => {
    try {
      const stored = localStorage.getItem('cloxel_user_id');
      if (stored && stored !== 'null' && stored !== 'undefined' && stored.trim() !== '') {
        return stored.trim();
      }
    } catch(e) {}
    return null;
  });
  const [ytStatus, setYtStatus] = useState(null);
  const [theme, setTheme] = useState(() => localStorage.getItem('cloxel_theme') || 'pastel');
  const [topic, setTopic] = useState('Space Exploration');
  const [duration, setDuration] = useState(20);
  const [videoType, setVideoType] = useState('short');
  const [fullScript, setFullScript] = useState('');

  const [fontName, setFontName] = useState('Arial.ttf');
  const [fontList, setFontList] = useState([
    'Arial.ttf', 'AgentOrange.ttf', 'BetsyFlanagan.ttf', 'CarbonBlock.ttf', 'Cartoon Blocks.ttf', 'GrapeSoda.ttf', 'HighLevel.ttf', 'RaceFlow.ttf',
    'YatraOne-Regular.ttf', 'RozhaOne-Regular.ttf', 'Kalam-Bold.ttf', 'Mukta-Bold.ttf', 'NotoSansDevanagari-Bold.ttf', 'NotoSansDevanagari-Regular.ttf', 'Modak-Regular.ttf', 'Ranga-Bold.ttf', 'TiroDevanagariHindi-Regular.ttf',
    'Ams Aaditya.ttf', 'Ams Aakash.ttf', 'Ams Aakul_1.ttf', 'Ams Aakul_2.ttf', 'Ams Aakul_3.ttf', 'Ams Aakul_7.ttf', 'Ams Aasmi.ttf', 'Ams Bhumi.ttf',
    'Ams Ganesh.ttf', 'Ams Glassy.ttf', 'Ams Jambo.ttf', 'Ams Kangna.ttf', 'Ams Kartik.ttf', 'Ams Manthan.ttf', 'Ams Minar.ttf', 'Ams Sandhya.ttf',
    'Ams Shikha.ttf', 'Ams Sudha.ttf', 'Ams Tushar.ttf', 'Ams Vasudeva.ttf', 'Ams Vedant.ttf', 'Ams kashi.ttf'
  ]);
  const [fontSize, setFontSize] = useState(220);
  const [fontColor, setFontColor] = useState('yellow');
  const [voiceId, setVoiceId] = useState('hi-IN-MadhurNeural');
  const [bgMusic, setBgMusic] = useState('cool.mp3');
  const [bgMusicList, setBgMusicList] = useState(['cool.mp3', 'cool1.mp3', 'cool2.mp3', 'cool3.mp3', 'cool4.mp3', 'cool5.mp3', 'random', 'none']);

  const [category, setCategory] = useState('✨ After Effect Video');
  const [afterEffectsSubstyle, setAfterEffectsSubstyle] = useState('documentary'); // 'documentary' | 'color_anime'
  const [customCategory, setCustomCategory] = useState('');

  const [generationMode, setGenerationMode] = useState('ultra');
  const [aspectRatio, setAspectRatio] = useState('9:16');
  const [filterStyle, setFilterStyle] = useState('warm_epic');

  // Song Video Studio States
  const [songSourceType, setSongSourceType] = useState('url'); // 'url' (default) | 'singer'
  const [songUrl, setSongUrl] = useState('');
  const [singerName, setSingerName] = useState('');
  const [songTitle, setSongTitle] = useState('');
  const [uploadedAudioFile, setUploadedAudioFile] = useState(null);
  const [uploadedAudioPath, setUploadedAudioPath] = useState('');
  const [isAudioUploading, setIsAudioUploading] = useState(false);
  const [uploadedEditVideoPath, setUploadedEditVideoPath] = useState('');
  const [uploadedEditVideoName, setUploadedEditVideoName] = useState('');
  const [uploadedEditVideoDur, setUploadedEditVideoDur] = useState(0);
  const [isEditVideoUploading, setIsEditVideoUploading] = useState(false);
  const [songVisualMode, setSongVisualMode] = useState('motion'); // 'motion' | 'video' | 'beat'
  const [beatBgType, setBeatBgType] = useState('photo'); // 'photo' (2 Photos) | 'video' (Looped Video + Logo)
  const [phonkLogoPath, setPhonkLogoPath] = useState('');
  const [phonkLogoName, setPhonkLogoName] = useState('');
  const [phonkLogoPreview, setPhonkLogoPreview] = useState('');
  const [isLogoUploading, setIsLogoUploading] = useState(false);
  const [phonkBgPath, setPhonkBgPath] = useState('');
  const [phonkBgName, setPhonkBgName] = useState('');
  const [phonkBgPreview, setPhonkBgPreview] = useState('');
  const [isBgUploading, setIsBgUploading] = useState(false);
  const [songLyrics, setSongLyrics] = useState('');
  const [songMood, setSongMood] = useState('romantic'); // 'romantic' | 'sad' | 'party' | 'lofi' | 'acoustic' | 'devotional' | 'phonk'
  const [phonkVisualizerStyle, setPhonkVisualizerStyle] = useState('primary');
  const [phonkVisCategory, setPhonkVisCategory] = useState('all');
  const [phonkVisSearch, setPhonkVisSearch] = useState('');
  const isAfterEffectEditorMode = (videoType === 'ultra') && (
    category === '🎬 After Effect Video Editor' ||
    (category || '').toLowerCase().includes('after effect video editor') ||
    (category || '').toLowerCase().includes('after effect song')
  );
  const isBlenderSongVideoMode = (videoType === 'ultra') && (
    category === '🎬 Blender Song Video' ||
    (category || '').toLowerCase().includes('blender song video')
  );
  const isSongVideoMode = (videoType === 'ultra') && !isBlenderSongVideoMode && (
    category === '🎵 Song Video' ||
    (category || '').toLowerCase().includes('song video')
  );
  const isCartoonBlender3DMaintenance = (videoType === 'ultra') && (
    category === '🎬 3D Cartoon Blender New' ||
    (category || '').toLowerCase().includes('3d cartoon blender') ||
    (category || '').toLowerCase().includes('cartoon blender new')
  );

  const [scenes, setScenes] = useState([
    { text: '', keyword: '' },
    { text: '', keyword: '' }
  ]);

  // Combined script text across fullScript and scenes chunks to detect video language in real-time
  const combinedScriptText = useMemo(() => {
    const fromScenes = (scenes || []).map(s => s.text || '').join(' ');
    return `${fullScript || ''} ${fromScenes}`.trim();
  }, [fullScript, scenes]);

  // Determine whether current video is Hindi, Hinglish, or English
  const scriptLanguage = useMemo(() => {
    // 1. If script text contains any Devanagari Hindi characters, it's 100% Hindi
    if (/[\u0900-\u097F]/.test(combinedScriptText)) {
      return 'hindi';
    }

    // 2. If script text is in Latin/English alphabet, check if it's Hinglish
    if (combinedScriptText.length > 5) {
      const lower = combinedScriptText.toLowerCase();
      const words = lower.replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean);
      const hinglishMarkers = new Set([
        "hai", "hain", "kya", "aap", "aur", "toh", "liye", "bhi", "nahi", "karein", "karenge",
        "hoga", "dost", "bhai", "sab", "yeh", "woh", "ek", "kar", "rahe", "the", "tha", "thi",
        "kaise", "kahan", "kab", "kyun", "sirf", "lekin", "agar", "apne", "apna", "meri", "mera",
        "tere", "tera", "hum", "tum", "wali", "wala", "wale", "batayein", "dekho", "dekhein",
        "karte", "karta", "karti", "raha", "rahi", "jaise", "waisa", "kuch", "baat", "pehle",
        "baad", "zaroor", "accha", "bahut", "shuru", "khatam"
      ]);
      const matchCount = words.filter(w => hinglishMarkers.has(w)).length;
      if (matchCount >= 2 || (voiceId && voiceId.startsWith('hi')) || (words.length > 0 && matchCount / words.length > 0.08)) {
        return 'hinglish';
      }
      return 'english';
    }

    // 3. Fallback when text is empty (initial state before generating/typing)
    if (voiceId && voiceId.startsWith('hi')) {
      return 'hindi';
    }
    return 'english';
  }, [combinedScriptText, voiceId]);

  const HINGLISH_FONT_SET = useMemo(() => new Set([
    'anton.ttf', 'bebas.ttf', 'roboto.ttf', 'arial.ttf', 'raceflow.ttf',
    'highlevel.ttf', 'carbonblock.ttf', 'grapesoda.ttf', 'tonight.ttf',
    'agentorange.ttf', 'cartoon blocks.ttf', 'funsized.ttf', 'gamebox-regular.ttf',
    'north face.ttf', 'vegasneon.ttf', 'wedgie regular.ttf', 'sf funk master.ttf'
  ]), []);

  // Filter font list dynamically: Hindi -> only Hindi fonts; Hinglish -> only Hinglish fonts; English -> only English fonts
  const filteredFontList = useMemo(() => {
    if (!fontList || fontList.length === 0) return ['Arial.ttf'];

    const isHindiFont = (f) => {
      const fl = f.toLowerCase();
      return fl.startsWith('ams ') || fl.includes('devanagari') || fl.includes('yatra') || fl.includes('rozha') || fl.includes('kalam') || fl.includes('mukta') || fl.includes('modak') || fl.includes('ranga') || fl.includes('tiro');
    };

    if (scriptLanguage === 'hindi') {
      const unicodeDevanagari = ['YatraOne-Regular.ttf', 'RozhaOne-Regular.ttf', 'Kalam-Bold.ttf', 'Mukta-Bold.ttf', 'NotoSansDevanagari-Bold.ttf', 'NotoSansDevanagari-Regular.ttf', 'Modak-Regular.ttf', 'Ranga-Bold.ttf', 'TiroDevanagariHindi-Regular.ttf'];
      const hindiFonts = fontList.filter(f => isHindiFont(f));
      hindiFonts.sort((a, b) => {
        const aRank = unicodeDevanagari.indexOf(a);
        const bRank = unicodeDevanagari.indexOf(b);
        if (aRank !== -1 && bRank !== -1) return aRank - bRank;
        if (aRank !== -1) return -1;
        if (bRank !== -1) return 1;
        return a.localeCompare(b);
      });
      return hindiFonts.length > 0 ? hindiFonts : fontList;
    } else if (scriptLanguage === 'hinglish') {
      const hinglishFonts = fontList.filter(f => !isHindiFont(f) && HINGLISH_FONT_SET.has(f.toLowerCase()));
      return hinglishFonts.length > 0 ? hinglishFonts : fontList.filter(f => !isHindiFont(f));
    } else {
      const engFonts = fontList.filter(f => !isHindiFont(f));
      return engFonts.length > 0 ? engFonts : fontList;
    }
  }, [fontList, scriptLanguage, HINGLISH_FONT_SET]);

  // Keep fontName synchronized with the active language font list
  useEffect(() => {
    if (filteredFontList.length > 0 && !filteredFontList.includes(fontName)) {
      setFontName(filteredFontList[0]);
    }
  }, [filteredFontList, fontName]);
  
  const [jobId, setJobId] = useState(null);
  const [jobStatus, setJobStatus] = useState(null);
  const [jobProgress, setJobProgress] = useState(0);
  const [jobStageMsg, setJobStageMsg] = useState('Initializing AI Video Pipeline...');
  const [renderError, setRenderError] = useState(null);
  const pollIntervalRef = useRef(null);
  const [cloudinaryUrl, setCloudinaryUrl] = useState(null);
  const [downloadUrl, setDownloadUrl] = useState(null);
  const [clientRenderPayload, setClientRenderPayload] = useState(null);
  const [isGeneratingScript, setIsGeneratingScript] = useState(false);
  const [history, setHistory] = useState(() => {
    try {
      const savedUserId = localStorage.getItem('cloxel_user_id');
      if (savedUserId) {
        const cached = localStorage.getItem(`user_history_cache_${savedUserId}`);
        if (cached) {
          const parsed = JSON.parse(cached);
          if (Array.isArray(parsed)) return parsed;
        }
      }
    } catch (e) {}
    return [];
  });
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [showPricingModal, setShowPricingModal] = useState(false);
  const [showPaymentSuccessModal, setShowPaymentSuccessModal] = useState(false);
  const [showAutoUploadModal, setShowAutoUploadModal] = useState(false);
  const [showStopScheduleWarningModal, setShowStopScheduleWarningModal] = useState(false);
  const [customAlert, setCustomAlert] = useState(null);
  const [playingHistoryVideo, setPlayingHistoryVideo] = useState(null);
  const [selectedPlan, setSelectedPlan] = useState('long');
  const [subStatus, setSubStatus] = useState(() => {
    const defaultSub = { free_demo_count: 2, has_active_subscription: false, plan_type: 'none' };
    try {
      const savedUserId = localStorage.getItem('cloxel_user_id');
      if (savedUserId) {
        const cached = localStorage.getItem(`user_sub_cache_${savedUserId}`);
        if (cached) {
          const parsed = JSON.parse(cached);
          if (parsed && typeof parsed === 'object') return parsed;
        }
      }
    } catch (e) {}
    return defaultSub;
  });
  const [isPaymentProcessing, setIsPaymentProcessing] = useState(false);
  const [enableCheckbox, setEnableCheckbox] = useState(false);
  const [autoSchedule, setAutoSchedule] = useState({
    schedule_enabled: false,
    short_auto_topic: true,
    short_topic: 'Space Exploration, AI Innovations',
    short_category: '🎲 Random / All Categories',
    short_voice: 'hi-IN-MadhurNeural',
    short_font: 'Arial.ttf',
    short_color: 'yellow',
    short_duration: 30,
    short_time: '10:00',
    short_language: 'hi',
    long_auto_topic: true,
    long_topic: 'Space Exploration, AI Technology',
    long_category: '🎲 Random / All Categories',
    long_voice: 'hi-IN-MadhurNeural',
    long_font: 'Arial.ttf',
    long_color: 'yellow',
    long_duration: 60,
    long_time: '18:00',
    long_language: 'hi',
    ultra_enabled: false,
    ultra_auto_topic: true,
    ultra_topic: 'History of Ancient Warriors',
    ultra_category: 'default',
    ultra_aspect_ratio: '16:9',
    ultra_voice: 'hi-IN-MadhurNeural',
    ultra_font: 'Arial.ttf',
    ultra_color: 'yellow',
    ultra_duration: 60,
    ultra_time: '21:00',
    ultra_singer_name: '',
    ultra_is_random_singer: true,
    ultra_song_title: '',
    ultra_song_mood: 'romantic',
    ultra_song_visual_mode: 'motion',
    ultra_phonk_visualizer_style: 'random',
    topics: 'Space Exploration, AI Innovations, Ancient Mysteries, Wealth & Finance',
    total_videos_created: 0,
    remaining_plan_videos: 60,
    next_scheduled_run: 'Short: Daily at 10:00 | Long: Daily at 18:00'
  });
  const [isGeneratingVideo, setIsGeneratingVideo] = useState(false);
  const [isSavingSchedule, setIsSavingSchedule] = useState(false);
  const [isUploadingPic, setIsUploadingPic] = useState(false);

  const [activeTourType, setActiveTourType] = useState(null);
  const [tourStep, setTourStep] = useState(0);
  const [scheduleTourStep, setScheduleTourStep] = useState(0);
  const isTourActive = !!activeTourType;

  useEffect(() => {
    if (!userId) {
      document.body.className = 'theme-dark';
    } else {
      document.body.className = theme === 'pastel' ? 'theme-pastel' : 'theme-dark';
    }
    localStorage.setItem('cloxel_theme', theme);
  }, [theme, userId]);

  useEffect(() => {
    if (!userId) return;
    const isNew = localStorage.getItem('cloxel_is_new_user');
    const completed = localStorage.getItem('cloxel_tour_completed');
    if (isNew || !completed) {
      const timer = setTimeout(() => {
        setActiveTourType('main');
        setTourStep(0);
      }, 700);
      return () => clearTimeout(timer);
    }
  }, [userId]);

  useEffect(() => {
    if (!showAutoUploadModal || !userId) return;
    const completed = localStorage.getItem('cloxel_schedule_tour_completed');
    if (!completed) {
      const timer = setTimeout(() => {
        setActiveTourType('schedule');
        setScheduleTourStep(0);
      }, 600);
      return () => clearTimeout(timer);
    }
  }, [showAutoUploadModal, userId]);

  const [spotlightRect, setSpotlightRect] = useState(null);

  const updateSpotlight = () => {
    if (!activeTourType) return;
    const steps = activeTourType === 'schedule' ? SCHEDULE_TOUR_STEPS : TOUR_STEPS;
    const currentStep = activeTourType === 'schedule' ? scheduleTourStep : tourStep;
    const stepTarget = steps[currentStep]?.targetId;
    if (stepTarget) {
      const el = document.getElementById(stepTarget);
      if (el) {
        const r = el.getBoundingClientRect();
        setSpotlightRect({
          left: r.left,
          top: r.top,
          width: r.width,
          height: r.height
        });
      }
    }
  };

  const getTourPlacement = () => {
    if (!spotlightRect || typeof window === 'undefined') {
      return {
        cardStyle: { bottom: '28px', right: '28px', left: 'auto', top: 'auto' },
        arrowDir: null
      };
    }

    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const cardWidth = 440;
    const cardHeight = 250;

    const targetLeft = spotlightRect.left;
    const targetRight = spotlightRect.left + spotlightRect.width;
    const targetTop = spotlightRect.top;
    const targetBottom = spotlightRect.top + spotlightRect.height;
    const targetCenterX = spotlightRect.left + spotlightRect.width / 2;
    const targetCenterY = spotlightRect.top + spotlightRect.height / 2;

    if (vw <= 640) {
      const isTargetInBottomHalf = targetCenterY > vh / 2;
      return {
        cardStyle: {
          left: '12px',
          right: '12px',
          width: 'calc(100% - 24px)',
          maxWidth: '100%',
          top: isTargetInBottomHalf ? '16px' : 'auto',
          bottom: isTargetInBottomHalf ? 'auto' : '16px'
        },
        arrowDir: isTargetInBottomHalf ? 'down' : 'up'
      };
    }

    const spaceLeft = targetLeft - 20;
    const spaceRight = vw - targetRight - 20;
    const isTargetOnRight = targetCenterX > vw / 2;

    if (targetTop < 120 && activeTourType !== 'schedule') {
      return {
        cardStyle: {
          right: '28px',
          bottom: '28px',
          left: 'auto',
          top: 'auto',
          maxWidth: `${cardWidth}px`
        },
        arrowDir: null
      };
    }

    if (activeTourType === 'schedule') {
      if (spaceRight >= 360) {
        const calculatedTop = Math.max(28, Math.min(vh - cardHeight - 28, targetTop));
        return {
          cardStyle: {
            right: '28px',
            top: `${calculatedTop}px`,
            left: 'auto',
            bottom: 'auto',
            maxWidth: `${Math.min(cardWidth, spaceRight - 10)}px`
          },
          arrowDir: 'left'
        };
      } else if (spaceLeft >= 360) {
        const calculatedTop = Math.max(28, Math.min(vh - cardHeight - 28, targetTop));
        return {
          cardStyle: {
            left: '28px',
            top: `${calculatedTop}px`,
            right: 'auto',
            bottom: 'auto',
            maxWidth: `${Math.min(cardWidth, spaceLeft - 10)}px`
          },
          arrowDir: 'right'
        };
      } else {
        const isTargetInBottomHalf = targetCenterY > vh / 2;
        return {
          cardStyle: {
            left: '50%',
            transform: 'translateX(-50%)',
            top: isTargetInBottomHalf ? '20px' : 'auto',
            bottom: isTargetInBottomHalf ? 'auto' : '20px',
            maxWidth: `${Math.min(cardWidth, vw - 32)}px`,
            width: 'calc(100% - 32px)'
          },
          arrowDir: isTargetInBottomHalf ? 'down' : 'up'
        };
      }
    }

    if (isTargetOnRight) {
      if (spaceLeft >= 360) {
        const effectiveCardWidth = Math.min(cardWidth, spaceLeft - 10);
        const cardRightDist = vw - targetLeft + 20;
        const calculatedBottom = Math.max(28, Math.min(vh - cardHeight - 28, vh - targetBottom));
        return {
          cardStyle: {
            right: `${cardRightDist}px`,
            bottom: `${calculatedBottom}px`,
            left: 'auto',
            top: 'auto',
            maxWidth: `${effectiveCardWidth}px`
          },
          arrowDir: 'right'
        };
      } else {
        if (targetTop >= cardHeight + 40) {
          return {
            cardStyle: {
              right: '24px',
              bottom: `${vh - targetTop + 20}px`,
              left: 'auto',
              top: 'auto',
              maxWidth: `${cardWidth}px`
            },
            arrowDir: 'down'
          };
        }
        return {
          cardStyle: {
            left: '24px',
            bottom: '24px',
            right: 'auto',
            top: 'auto',
            maxWidth: `${cardWidth}px`
          },
          arrowDir: 'right'
        };
      }
    }

    if (spaceRight >= 360) {
      return {
        cardStyle: {
          right: '28px',
          bottom: '28px',
          left: 'auto',
          top: 'auto',
          maxWidth: `${cardWidth}px`
        },
        arrowDir: 'left'
      };
    } else {
      return {
        cardStyle: {
          right: '24px',
          bottom: '24px',
          left: 'auto',
          top: 'auto',
          maxWidth: `${cardWidth}px`
        },
        arrowDir: null
      };
    }
  };

  useEffect(() => {
    if (!activeTourType) {
      setSpotlightRect(null);
      return;
    }
    const currentSteps = activeTourType === 'schedule' ? SCHEDULE_TOUR_STEPS : TOUR_STEPS;
    const currentStepIndex = activeTourType === 'schedule' ? scheduleTourStep : tourStep;
    const stepTarget = currentSteps[currentStepIndex]?.targetId;
    if (stepTarget) {
      const el = document.getElementById(stepTarget);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        updateSpotlight();
        const t1 = setTimeout(updateSpotlight, 100);
        const t2 = setTimeout(updateSpotlight, 300);
        const t3 = setTimeout(updateSpotlight, 600);
        return () => {
          clearTimeout(t1);
          clearTimeout(t2);
          clearTimeout(t3);
        };
      }
    }
  }, [activeTourType, tourStep, scheduleTourStep]);

  useEffect(() => {
    if (!activeTourType) return;
    window.addEventListener('resize', updateSpotlight);
    window.addEventListener('scroll', updateSpotlight, true);
    return () => {
      window.removeEventListener('resize', updateSpotlight);
      window.removeEventListener('scroll', updateSpotlight, true);
    };
  }, [activeTourType, tourStep, scheduleTourStep]);

  const handleCloseTour = () => {
    if (activeTourType === 'schedule') {
      localStorage.setItem('cloxel_schedule_tour_completed', 'true');
    } else {
      localStorage.setItem('cloxel_tour_completed', 'true');
      localStorage.removeItem('cloxel_is_new_user');
    }
    setActiveTourType(null);
    setSpotlightRect(null);
  };

  const handleNextTourStep = () => {
    const currentSteps = activeTourType === 'schedule' ? SCHEDULE_TOUR_STEPS : TOUR_STEPS;
    const currentStepIndex = activeTourType === 'schedule' ? scheduleTourStep : tourStep;
    if (currentStepIndex < currentSteps.length - 1) {
      if (activeTourType === 'schedule') {
        setScheduleTourStep(prev => prev + 1);
      } else {
        setTourStep(prev => prev + 1);
      }
    } else {
      handleCloseTour();
    }
  };

  const handlePrevTourStep = () => {
    if (activeTourType === 'schedule') {
      if (scheduleTourStep > 0) {
        setScheduleTourStep(prev => prev - 1);
      }
    } else {
      if (tourStep > 0) {
        setTourStep(prev => prev - 1);
      }
    }
  };

  const toggleTheme = () => {
    setTheme(prev => {
      const nextTheme = prev === 'pastel' ? 'dark' : 'pastel';
      document.body.className = nextTheme === 'pastel' ? 'theme-pastel' : 'theme-dark';
      return nextTheme;
    });
  };

  const triggerAlert = (title, message, icon = '⚠️', type = 'info', onConfirm = null, confirmText = 'OK', cancelText = 'Cancel') => {
    setCustomAlert({
      title,
      message,
      icon,
      type,
      onConfirm,
      confirmText,
      cancelText
    });
  };

  const openPricingModal = (plan = 'long') => {
    if (plan && typeof setSelectedPlan === 'function') {
      setSelectedPlan(plan);
    }
    setIsSidebarOpen(false);
    setShowAutoUploadModal(false);
    setShowStopScheduleWarningModal(false);
    setCustomAlert(null);
    setShowPricingModal(true);
  };

  const fetchWithTimeout = async (url, options = {}, timeoutMs = 12000) => {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const response = await fetch(url, { ...options, signal: controller.signal });
      clearTimeout(timer);
      return response;
    } catch (err) {
      clearTimeout(timer);
      throw err;
    }
  };

  const fetchSubscriptionStatus = async () => {
    if (!userId) return;
    try {
      const response = await fetch(`${API_BASE}/user-subscription/${userId}`);
      if (response.ok) {
        const data = await response.json();
        setSubStatus(data);
        try {
          localStorage.setItem(`user_sub_cache_${userId}`, JSON.stringify(data));
        } catch (e_cache) {}
      }
    } catch (e) {
      console.error("Failed to fetch subscription status:", e);
    }
  };

  const fetchAutoSchedule = async () => {
    if (!userId) return;
    try {
      const res = await fetchWithTimeout(`${API_BASE}/get-auto-schedule/${userId}`);
      if (res.ok) {
        const data = await res.json();
        setAutoSchedule(data);
        setEnableCheckbox(!!data.schedule_enabled);
      }
    } catch (e) {
      console.error("Failed to fetch auto schedule:", e);
    }
  };

  const fetchHistory = async () => {
    if (!userId) return;
    try {
      const response = await fetch(`${API_BASE}/history/${userId}`);
      if (response.ok) {
        const data = await response.json();
        const newHist = data.history || [];
        setHistory(newHist);
        try {
          localStorage.setItem(`user_history_cache_${userId}`, JSON.stringify(newHist));
        } catch (e_hist) {}
      }
    } catch (e) {
      console.error("Failed to fetch history:", e);
    }
  };

  const fetchBgMusicAndFonts = async () => {
    try {
      const resM = await fetchWithTimeout(`${API_BASE}/bg-music-list`);
      if (resM.ok) {
        const dataM = await resM.json();
        if (dataM.music_tracks && dataM.music_tracks.length > 0) {
          setBgMusicList(['cool.mp3', 'cool1.mp3', 'cool2.mp3', 'cool3.mp3', 'cool4.mp3', 'cool5.mp3', 'random', 'none', ...dataM.music_tracks.filter(t => !['cool.mp3', 'cool1.mp3', 'cool2.mp3', 'cool3.mp3', 'cool4.mp3', 'cool5.mp3'].includes(t))]);
        }
      }
      const resF = await fetch(`${API_BASE}/fonts-list`);
      if (resF.ok) {
        const dataF = await resF.json();
        if (dataF.fonts && dataF.fonts.length > 0) {
          setFontList(dataF.fonts);
        }
      }
    } catch (e) {
      console.error("Failed to fetch bg music or fonts:", e);
    }
  };

  const fetchYoutubeStatus = async () => {
    if (!userId) return;
    try {
      const res = await fetchWithTimeout(`${API_BASE}/youtube/status/${userId}`);
      if (res.ok) {
        const data = await res.json();
        setYtStatus(data);
      }
    } catch (e) {
      console.error("Failed to fetch YouTube status:", e);
    }
  };

  useEffect(() => {
    Promise.allSettled([
      fetchBgMusicAndFonts(),
      userId ? fetchHistory() : Promise.resolve(),
      userId ? fetchSubscriptionStatus() : Promise.resolve(),
      userId ? fetchAutoSchedule() : Promise.resolve(),
      userId ? fetchYoutubeStatus() : Promise.resolve()
    ]);
  }, [userId]);

  // 🔄 Seamless Active Job Persistence & Recovery Across Page Refreshes
  useEffect(() => {
    if (!userId) return;
    try {
      const savedJobRaw = localStorage.getItem(`cloxel_active_job_${userId}`);
      if (savedJobRaw) {
        const savedJob = JSON.parse(savedJobRaw);
        if (savedJob && savedJob.jobId) {
          // If older than 20 mins, discard stale item
          if (Date.now() - (savedJob.startedAt || 0) > 20 * 60 * 1000) {
            localStorage.removeItem(`cloxel_active_job_${userId}`);
            return;
          }

          console.log("🔍 Checking active video job after page load:", savedJob.jobId);
          fetch(`${API_BASE}/status/${savedJob.jobId}`)
            .then(res => res.json())
            .then(data => {
              if (data.status === 'processing' || data.status === 'initializing') {
                console.log("🎬 Resuming video rendering after page refresh:", savedJob.jobId);
                setJobId(savedJob.jobId);
                setJobStatus(data.status);
        if (typeof data.progress === 'number') {
          setJobProgress((prev) => Math.max(prev, Math.min(99, data.progress)));
        } else if (data.status === 'processing') {
          setJobProgress((prev) => (prev < 92 ? Math.min(92, prev + 1) : prev));
        }
        if (data.progress_message) {
          setJobStageMsg(data.progress_message);
        }
                setIsGeneratingVideo(true);
                pollStatus(savedJob.jobId);
              } else if (data.status === 'completed') {
                localStorage.removeItem(`cloxel_active_job_${userId}`);
                if (data.cloudinary_url) {
                  setCloudinaryUrl(data.cloudinary_url);
                }
                setDownloadUrl(`${API_BASE}/download/${savedJob.jobId}`);
                fetchHistory();
                fetchSubscriptionStatus();
              } else if (data.status === 'cancelled') {
                localStorage.removeItem(`cloxel_active_job_${userId}`);
                setIsGeneratingVideo(false);
                setJobStatus(null);
              } else {
                localStorage.removeItem(`cloxel_active_job_${userId}`);
                setIsGeneratingVideo(false);
                setJobStatus(null);
                const rawMsg = data.raw_error || data.error || "";
                if (rawMsg) {
                  const friendly = formatUserFriendlyError(rawMsg);
                  setRenderError(friendly);
                }
              }
            })
            .catch(err => {
              console.warn("Could not reach status endpoint, resuming poll:", err);
              setJobId(savedJob.jobId);
              setJobStatus('processing');
              setIsGeneratingVideo(true);
              pollStatus(savedJob.jobId);
            });
        }
      }
    } catch (e) {
      console.error("Failed to restore active job:", e);
    }
  }, [userId]);

  const handleSaveAutoSchedule = async (explicitEnabledState = null) => {
    if (!userId || isSavingSchedule) return;
    if (!subStatus.has_active_subscription) {
      triggerAlert(
        "Active Membership Required",
        "Auto-Schedule & YouTube Auto-Upload are exclusive to active paid members. Please upgrade your plan to activate auto-scheduling!",
        "🔒",
        "danger",
        () => {
          setShowAutoUploadModal(false);
          setShowPricingModal(true);
        },
        "Upgrade Membership Plan →"
      );
      return;
    }

    const finalEnabledState = explicitEnabledState !== null ? explicitEnabledState : enableCheckbox;

    if (finalEnabledState) {
      if (!enableCheckbox) {
        triggerAlert(
          "Checkbox Selection Required",
          "Please check the \"ENABLE DAILY AUTOMATED AI VIDEO GENERATION & YOUTUBE UPLOAD\" checkbox first before clicking the Start button!",
          "☑️",
          "info"
        );
        return;
      }

      if (!ytStatus || !ytStatus.linked) {
        triggerAlert(
          "🔴 YouTube Channel Not Connected",
          "Your YouTube channel is NOT connected yet!\n\nPlease open the ☰ Menu Drawer and link your YouTube account first before starting the Auto-Publishing Engine.",
          "📺",
          "danger",
          () => {
            setShowAutoUploadModal(false);
            setIsSidebarOpen(true);
          },
          "🔗 Open ☰ Menu & Connect YouTube →"
        );
        return;
      }
    }

    if (finalEnabledState && autoSchedule.ultra_enabled) {
      if (!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default' || autoSchedule.ultra_category.trim() === '') {
        triggerAlert("Ultra Category Required", "Please choose an Ultra Category / Niche from the dropdown before activating your schedule!", "⚠️", "warning");
        return;
      }
    }

    setIsSavingSchedule(true);
    try {
      const res = await fetch(`${API_BASE}/save-auto-schedule`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          internal_id: userId,
          schedule_enabled: finalEnabledState,
          
          short_auto_topic: autoSchedule.short_auto_topic !== false,
          short_topic: autoSchedule.short_topic || 'Space Exploration, AI Innovations',
          short_category: autoSchedule.short_category || 'Random',
          short_voice: autoSchedule.short_voice || 'hi-IN-MadhurNeural',
          short_font: autoSchedule.short_font || 'Arial.ttf',
          short_color: autoSchedule.short_color || 'yellow',
          short_duration: autoSchedule.short_duration || 20,
          short_time: autoSchedule.short_time || '10:00',
          short_language: ((autoSchedule.short_voice || '').startsWith('hi') || (autoSchedule.short_voice || '').includes('hf_') || (autoSchedule.short_voice || '').includes('hm_')) ? 'hi' : (((autoSchedule.short_voice || '').startsWith('en') || (autoSchedule.short_voice || '').includes('kokoro')) ? 'en' : 'hi'),

          long_auto_topic: autoSchedule.long_auto_topic !== false,
          long_topic: autoSchedule.long_topic || 'Space Exploration, AI Technology',
          long_category: autoSchedule.long_category || 'Random',
          long_voice: autoSchedule.long_voice || 'hi-IN-MadhurNeural',
          long_font: autoSchedule.long_font || 'Arial.ttf',
          long_color: autoSchedule.long_color || 'yellow',
          long_duration: autoSchedule.long_duration || 60,
          long_time: autoSchedule.long_time || '18:00',
          long_language: ((autoSchedule.long_voice || '').startsWith('hi') || (autoSchedule.long_voice || '').includes('hf_') || (autoSchedule.long_voice || '').includes('hm_')) ? 'hi' : (((autoSchedule.long_voice || '').startsWith('en') || (autoSchedule.long_voice || '').includes('kokoro')) ? 'en' : 'hi'),

          ultra_enabled: autoSchedule.ultra_enabled || false,
          ultra_auto_topic: autoSchedule.ultra_auto_topic !== false,
          ultra_topic: autoSchedule.ultra_topic || 'History of Ancient Warriors',
          ultra_category: (autoSchedule.ultra_category && autoSchedule.ultra_category !== 'default') ? autoSchedule.ultra_category : 'default',
          ultra_aspect_ratio: autoSchedule.ultra_aspect_ratio || '16:9',
          ultra_voice: autoSchedule.ultra_voice || 'hi-IN-MadhurNeural',
          ultra_font: autoSchedule.ultra_font || 'Arial.ttf',
          ultra_color: autoSchedule.ultra_color || 'yellow',
          ultra_duration: autoSchedule.ultra_duration || 60,
          ultra_time: autoSchedule.ultra_time || '21:00',
          ultra_language: ((autoSchedule.ultra_voice || '').startsWith('hi') || (autoSchedule.ultra_voice || '').includes('hf_') || (autoSchedule.ultra_voice || '').includes('hm_')) ? 'hi' : (((autoSchedule.ultra_voice || '').startsWith('en') || (autoSchedule.ultra_voice || '').includes('kokoro')) ? 'en' : 'hi'),
          ultra_singer_name: autoSchedule.ultra_singer_name || '',
          ultra_is_random_singer: autoSchedule.ultra_is_random_singer !== false,
          ultra_song_title: autoSchedule.ultra_song_title || '',
          ultra_song_mood: autoSchedule.ultra_song_mood || 'romantic',
          ultra_song_visual_mode: autoSchedule.ultra_song_visual_mode || 'motion',
          ultra_phonk_visualizer_style: autoSchedule.ultra_phonk_visualizer_style || 'random'
        })
      });
      if (res.ok) {
        await fetchAutoSchedule();
        setShowAutoUploadModal(false);

        if (finalEnabledState) {
          triggerAlert(
            "⚡ Auto-Publishing Engine ACTIVE & SAVED IN DB",
            "Saved to backend database! Your account is now active for daily 1-hour pre-rendering & automated YouTube publishing.",
            "🟢",
            "success"
          );
        } else {
          triggerAlert(
            "🛑 Auto-Publishing Engine STOPPED",
            "Auto-publishing has been stopped and saved in your profile database.",
            "🛑",
            "info"
          );
        }
      } else {
        const errData = await res.json();
        triggerAlert("Error", errData.detail || "Failed to save schedule settings.", "⚠️", "danger");
      }
    } catch (err) {
      triggerAlert("Error", "Error saving auto schedule.", "⚠️", "danger");
    } finally {
      setIsSavingSchedule(false);
    }
  };

  const handleLoginSuccess = (id, userObj = {}) => {
    setUserId(id);
    localStorage.setItem('cloxel_user_id', id);
    if (userObj.email) localStorage.setItem('cloxel_user_email', userObj.email.toLowerCase());
    if (userObj.phone) localStorage.setItem('cloxel_user_phone', userObj.phone);
  };

  const handleLogout = () => {
    try {
      localStorage.clear();
      sessionStorage.clear();
      localStorage.removeItem('cloxel_user_id');
      localStorage.removeItem('user_data');
    } catch (e) {
      console.error("Error clearing browser storage:", e);
    }

    setUserId(null);
    setHistory([]);
    setFullScript('');
    setTopic('Space Exploration');
    setJobId(null);
    setJobStatus(null);
    setCloudinaryUrl(null);
    setDownloadUrl(null);
    setPlayingHistoryVideo(null);
    setIsSidebarOpen(false);
    setShowPricingModal(false);
    setShowAutoUploadModal(false);
    setShowStopScheduleWarningModal(false);
    setCustomAlert(null);
    setSubStatus({ free_demo_count: 2, has_active_subscription: false, plan_type: 'none' });

    window.location.href = window.location.origin + window.location.pathname;
  };

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get('yt_success')) {
      alert('YouTube Account successfully linked!');
      window.history.replaceState({}, document.title, window.location.pathname);
    } else if (params.get('yt_error')) {
      alert(`YouTube Link Error: ${params.get('yt_error')}`);
      window.history.replaceState({}, document.title, window.location.pathname);
    }

    const sceneDuration = duration <= 60 ? 10 : (duration <= 180 ? 12 : 15);
    const chunkCount = Math.max(1, Math.round(duration / sceneDuration));
    setScenes(prev => {
      if (prev.length === chunkCount) return prev;
      const newScenes = [...prev];
      if (newScenes.length < chunkCount) {
        while (newScenes.length < chunkCount) {
          newScenes.push({ text: '', keyword: '' });
        }
      } else {
        newScenes.length = chunkCount;
      }
      return newScenes;
    });
  }, [duration]);

  const handleSceneChange = (index, field, value) => {
    const newScenes = [...scenes];
    newScenes[index][field] = value;
    setScenes(newScenes);
  };

  const isLimitExhausted = !subStatus.has_active_subscription && !subStatus.has_active_ultra_subscription && (subStatus.free_demo_count !== undefined ? subStatus.free_demo_count <= 0 : false);

  const getEffectiveCategory = () => {
    const curCat = category || '✨ After Effect Video';
    return curCat.includes('Custom Category') ? (customCategory || 'Random') : curCat;
  };

  const handleAutoGenerate = async () => {
    if (isLimitExhausted) {
      triggerAlert(
        "🔒 Free Demo Limit Reached!",
        "You have completed your 2 free demo videos & scripts. Please upgrade to a Premium Plan to generate unlimited scripts & videos!",
        "🔒",
        "warning",
        () => openPricingModal('long'),
        "Upgrade to Premium 🚀"
      );
      openPricingModal('long');
      return;
    }
    setIsGeneratingScript(true);
    const finalCategory = getEffectiveCategory();
    try {
      const response = await fetch(`${API_BASE}/generate-script`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          topic: topic,
          category: finalCategory,
          duration_seconds: duration,
          video_type: videoType,
          language: voiceId && voiceId.startsWith('hi') ? 'hi' : 'en',
          voice: voiceId
        })
      });
      const data = await response.json();
      if (data.full_script) {
        setFullScript(data.full_script);
      }
      if (data.scenes && data.scenes.length > 0) {
        setScenes(data.scenes);
        if (!data.full_script) {
          const combinedScript = data.scenes.map(s => s.text).join(" ");
          setFullScript(combinedScript);
        }
      }
    } catch (error) {
      console.error("Script generation error:", error);
    } finally {
      setIsGeneratingScript(false);
    }
  };

  const handleAudioFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const allowed = ['.mp3', '.wav', '.m4a', '.aac', '.ogg', '.webm'];
    const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
    if (!allowed.includes(ext)) {
      triggerAlert("Invalid Audio Format", "Please select an MP3, WAV, M4A, or AAC audio file.", "⚠️", "warning");
      return;
    }

    setUploadedAudioFile(file);
    setIsAudioUploading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API_BASE}/upload-song-audio`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.status === 'success' && data.file_path) {
        setUploadedAudioPath(data.file_path);
        triggerAlert("✅ Audio Uploaded", `"${file.name}" uploaded successfully and ready for video generation!`, "🎵", "success");
      } else {
        triggerAlert("Upload Failed", data.detail || "Could not upload audio file.", "❌", "danger");
      }
    } catch (err) {
      triggerAlert("Upload Error", `Failed to upload audio: ${err.message}`, "❌", "danger");
    } finally {
      setIsAudioUploading(false);
    }
  };

  const handleLogoUpload = async (file) => {
    if (!file) return;
    setIsLogoUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('asset_type', 'logo');
      const res = await fetch(`${API_BASE}/upload-phonk-asset`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.status === 'success' && data.file_path) {
        setPhonkLogoPath(data.file_path);
        setPhonkLogoName(file.name);
        setPhonkLogoPreview(URL.createObjectURL(file));
        triggerAlert("🎯 Center Logo Uploaded", `"${file.name}" uploaded successfully for center emblem!`, "🖼️", "success");
      } else {
        triggerAlert("Upload Failed", data.detail || "Could not upload logo image.", "❌", "danger");
      }
    } catch (err) {
      triggerAlert("Upload Error", `Failed to upload logo: ${err.message}`, "❌", "danger");
    } finally {
      setIsLogoUploading(false);
    }
  };

  const handleBgMediaUpload = async (file) => {
    if (!file) return;
    setIsBgUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('asset_type', 'bg');
      const res = await fetch(`${API_BASE}/upload-phonk-asset`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.status === 'success' && data.file_path) {
        setPhonkBgPath(data.file_path);
        setPhonkBgName(file.name);
        setPhonkBgPreview(URL.createObjectURL(file));
        const isVid = file.type.startsWith('video/') || /\.(mp4|mov|webm)$/i.test(file.name);
        if (isVid) setBeatBgType('video');
        triggerAlert("🌄 Background Media Uploaded", `"${file.name}" uploaded successfully!`, "🎨", "success");
      } else {
        triggerAlert("Upload Failed", data.detail || "Could not upload background media.", "❌", "danger");
      }
    } catch (err) {
      triggerAlert("Upload Error", `Failed to upload background: ${err.message}`, "❌", "danger");
    } finally {
      setIsBgUploading(false);
    }
  };

  const handleEditVideoUpload = async (file) => {
    if (!file) return;
    setIsEditVideoUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API_BASE}/upload-edit-video`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.status === 'success' && data.file_path) {
        setUploadedEditVideoPath(data.file_path);
        setUploadedEditVideoName(data.filename || file.name);
        setUploadedEditVideoDur(data.duration || 0);
        triggerAlert("✅ Video Uploaded", `"${file.name}" ready for AI After Effects editing!`, "🎬", "success");
      } else {
        triggerAlert("Upload Failed", data.detail || "Could not upload video file.", "❌", "danger");
      }
    } catch (err) {
      triggerAlert("Upload Error", `Failed to upload video: ${err.message}`, "❌", "danger");
    } finally {
      setIsEditVideoUploading(false);
    }
  };

  const handleGenerateVideo = async () => {
    if (isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing' || jobStatus === 'client_rendering') return;

    if (isAfterEffectEditorMode && !uploadedEditVideoPath) {
      triggerAlert("🎬 Upload Your Video First", "Please upload an MP4/MOV/MKV video file for AI After Effects editing!", "🎬", "warning");
      return;
    }

    if (isSongVideoMode) {
      if (!singerName.trim()) {
        triggerAlert("🎙️ Singer / Artist Name Required", "Please enter the Singer or Artist name (e.g. Darshan Raval, Arijit Singh)!", "🎙️", "warning");
        return;
      }
    }

    if (isCartoonBlender3DMaintenance) {
      const hasStorySource = Boolean(
        (songUrl && songUrl.trim()) ||
        (fullScript && fullScript.trim()) ||
        (topic && topic.trim()) ||
        (uploadedAudioPath && uploadedAudioPath.trim())
      );
      if (!hasStorySource) {
        triggerAlert(
          "🎬 Story / Voice Source Required",
          "3D Blender Explainer video banane ke liye kam se kam ek option zaroor dein: YouTube Video Link, Written Script/Topic, ya Voiceover Audio Upload!",
          "🎬",
          "warning"
        );
        return;
      }
    }

    if (isBlenderSongVideoMode) {
      const hasSongSource = Boolean(
        (songUrl && songUrl.trim()) ||
        (singerName && singerName.trim()) ||
        (songTitle && songTitle.trim()) ||
        (uploadedAudioPath && uploadedAudioPath.trim())
      );
      if (!hasSongSource) {
        triggerAlert(
          "🎶 Song Source Required",
          "Blender Song Video ke liye kam se kam ek option zaroor dein: YouTube Song Link, Singer/Song Name, ya Song Audio Upload!",
          "🎶",
          "warning"
        );
        return;
      }
    }

    if (isLimitExhausted) {
      triggerAlert(
        "🔒 Free Demo Limit Reached!",
        "You have completed your 2 free demo videos. Please upgrade to a Premium Plan to generate unlimited videos!",
        "🔒",
        "warning",
        () => openPricingModal('long'),
        "Upgrade to Premium 🚀"
      );
      openPricingModal('long');
      return;
    }

    setRenderError(null);
    setIsGeneratingVideo(true);
    setJobStatus('initializing');
    setJobProgress(4);
    setJobStageMsg('Preparing AI Director & Audio Engine...');
    setJobId(null);
    setCloudinaryUrl(null);
    setDownloadUrl(null);
    setClientRenderPayload(null);
    
    try {
      const response = await fetch(`${API_BASE}/generate-custom-video`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic: isSongVideoMode
            ? `${singerName} ${songTitle || 'Hit Song'}`.trim()
            : topic,
          category: getEffectiveCategory(),
          after_effects_substyle: videoType === 'ultra'
            ? (generationMode === 'documentary' 
                ? 'documentary' 
                : ((category && category.includes('Color Anime')) ? 'color_anime' : afterEffectsSubstyle))
            : '',
          scenes: scenes,
          font_name: fontName,
          font_color: fontColor,
          font_size: parseInt(fontSize),
          voice_id: voiceId,
          language: voiceId && voiceId.startsWith('en') ? 'en' : 'hi',
          video_type: videoType,
          full_script: isSongVideoMode ? '' : fullScript,
          bg_music: bgMusic,
          user_id: userId,
          mode: videoType === 'ultra' ? (isSongVideoMode ? songVisualMode : generationMode) : videoType,
          aspect_ratio: videoType === 'short' ? '9:16' : (videoType === 'long' ? '16:9' : (aspectRatio || '16:9')),
          filter_style: videoType === 'ultra' ? filterStyle : 'none',
          duration: duration,
          song_url: songUrl,
          song_source_type: songSourceType,
          singer_name: singerName,
          song_title: songTitle,
          song_visual_mode: songVisualMode,
          song_lyrics: isSongVideoMode ? ((songMood === 'phonk' || songVisualMode === 'beat' || songVisualMode === 'video_beat') ? '' : (songLyrics || '')) : '',
          song_mood: songMood,
          phonk_visualizer_style: phonkVisualizerStyle,
          phonk_logo_image_path: phonkLogoPath || null,
          phonk_bg_image_path: phonkBgPath || null,
          beat_bg_type: (songVisualMode === 'video_beat') ? 'video' : beatBgType,
          uploaded_audio_path: uploadedAudioPath,
          uploaded_video_path: uploadedEditVideoPath || null
        })
      });
      const data = await response.json();
      if (data.job_id) {
        setJobId(data.job_id);
        setJobStatus('processing');
        if (userId) {
          try {
            localStorage.setItem(`cloxel_active_job_${userId}`, JSON.stringify({
              jobId: data.job_id,
              userId: userId,
              videoType: videoType,
              topic: isSongVideoMode ? `${singerName} ${songTitle}` : topic,
              startedAt: Date.now()
            }));
          } catch (e) {}
        }
        pollStatus(data.job_id);
      } else if (data.detail) {
        setIsGeneratingVideo(false);
        setJobStatus(null);
        const detailStr = typeof data.detail === 'string' ? data.detail : (Array.isArray(data.detail) ? data.detail.map(e => e.msg || JSON.stringify(e)).join(', ') : JSON.stringify(data.detail));
        const alertTitle = (detailStr && (detailStr.toLowerCase().includes("daily") || detailStr.toLowerCase().includes("quota")))
          ? "⚠️ Daily Limit Reached"
          : "⚠️ Generation Notice";
        const friendly = formatUserFriendlyError(detailStr);
        setRenderError({
          title: alertTitle,
          reason: detailStr,
          action: "Please review your account quota or click Retry."
        });
        triggerAlert(alertTitle, detailStr, "⚠️", "warning", () => { setRenderError(null); handleGenerateVideo(); }, "🔄 Retry Video Generation", "Dismiss");
      } else if (data.error || data.message) {
        setIsGeneratingVideo(false);
        setJobStatus(null);
        const raw = data.error || data.message;
        const friendly = formatUserFriendlyError(raw);
        setRenderError(friendly);
        triggerAlert(friendly.title, `${friendly.reason}\n\n💡 ${friendly.action}`, "⚠️", "warning", () => { setRenderError(null); handleGenerateVideo(); }, "🔄 Retry Video Generation", "Dismiss");
      } else {
        setIsGeneratingVideo(false);
        setJobStatus(null);
        const friendly = formatUserFriendlyError("Failed to start video generation.");
        setRenderError(friendly);
        triggerAlert("⚠️ Generation Error", "Failed to start video generation. Please check your account subscription or login status.", "⚠️", "warning", () => { setRenderError(null); handleGenerateVideo(); }, "🔄 Retry Video Generation", "Dismiss");
      }
    } catch (error) {
      setIsGeneratingVideo(false);
      setJobStatus(null);
      const friendly = formatUserFriendlyError(error?.message || "Failed to connect to video generator backend.");
      setRenderError(friendly);
      triggerAlert(friendly.title, `${friendly.reason}\n\n💡 ${friendly.action}`, "⚠️", "warning", () => { setRenderError(null); handleGenerateVideo(); }, "🔄 Retry Video Generation", "Dismiss");
    }
  };

  const pollStatus = async (id) => {
    let notFoundStrikes = 0;
    let networkErrorStrikes = 0;
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = null;
    }
    pollIntervalRef.current = setInterval(async () => {
      try {
        const response = await fetch(`${API_BASE}/status/${id}`);
        if (!response.ok) {
          networkErrorStrikes++;
          if (networkErrorStrikes >= 6) {
            if (pollIntervalRef.current) {
              clearInterval(pollIntervalRef.current);
              pollIntervalRef.current = null;
            }
            if (userId) {
              try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
            }
            setJobStatus(null);
            setIsGeneratingVideo(false);
            const friendly = formatUserFriendlyError("SERVER_RESTARTED");
            setRenderError(friendly);
            triggerAlert(
              friendly.title,
              `${friendly.reason}\n\n💡 ${friendly.action}`,
              "⚠️",
              "warning",
              () => { setRenderError(null); handleGenerateVideo(); },
              "🔄 Retry Video Generation",
              "Dismiss"
            );
          }
          return;
        }

        networkErrorStrikes = 0;
        const data = await response.json();
        
        if (data.status === 'not_found') {
          notFoundStrikes++;
          if (notFoundStrikes >= 3) {
            if (pollIntervalRef.current) {
              clearInterval(pollIntervalRef.current);
              pollIntervalRef.current = null;
            }
            if (userId) {
              try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
            }
            setJobStatus(null);
            setIsGeneratingVideo(false);
            const friendly = formatUserFriendlyError("SERVER_RESTARTED");
            setRenderError(friendly);
            triggerAlert(
              friendly.title,
              `${friendly.reason}\n\n💡 ${friendly.action}`,
              "⚠️",
              "warning",
              () => { setRenderError(null); handleGenerateVideo(); },
              "🔄 Retry Video Generation",
              "Dismiss"
            );
          }
          return;
        }

        notFoundStrikes = 0;
        if (data.status === 'client_render_ready' && data.client_render_payload) {
          if (pollIntervalRef.current) {
            clearInterval(pollIntervalRef.current);
            pollIntervalRef.current = null;
          }
          setClientRenderPayload(data.client_render_payload);
          setJobStatus('client_rendering');
          return;
        }
        setJobStatus(data.status);
        if (typeof data.progress === 'number') {
          setJobProgress((prev) => Math.max(prev, Math.min(99, data.progress)));
        } else if (data.status === 'processing') {
          setJobProgress((prev) => (prev < 92 ? Math.min(92, prev + 1) : prev));
        }
        if (data.progress_message) {
          setJobStageMsg(data.progress_message);
        }
        
        if (data.status === 'completed' || data.status === 'failed' || data.status === 'cancelled') {
          if (pollIntervalRef.current) {
            clearInterval(pollIntervalRef.current);
            pollIntervalRef.current = null;
          }
          if (userId) {
            try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
          }
          setIsGeneratingVideo(false);

          if (data.status === 'completed') {
            setRenderError(null);
            if (data.cloudinary_url) {
              setCloudinaryUrl(data.cloudinary_url);
            }
            setDownloadUrl(`${API_BASE}/download/${id}`);
            if (userId) {
              fetchHistory();
              fetchSubscriptionStatus();
            }
          } else if (data.status === 'cancelled') {
            setJobStatus(null);
            setRenderError(null);
          } else if (data.status === 'failed') {
            setJobStatus(null);
            const rawMsg = data.raw_error || data.error || "";
            const fallbackFriendly = formatUserFriendlyError(rawMsg);
            const friendly = {
              title: data.error_title || fallbackFriendly.title,
              reason: data.error_reason || fallbackFriendly.reason,
              action: data.error_action || fallbackFriendly.action
            };
            setRenderError(friendly);
            triggerAlert(
              friendly.title,
              `${friendly.reason}\n\n💡 ${friendly.action}`,
              "⚠️",
              "warning",
              () => { setRenderError(null); handleGenerateVideo(); },
              "🔄 Retry Video Generation",
              "Dismiss"
            );
          }
        }
      } catch (e) {
        console.error("Poll status error:", e);
        networkErrorStrikes++;
        if (networkErrorStrikes >= 6) {
          if (pollIntervalRef.current) {
            clearInterval(pollIntervalRef.current);
            pollIntervalRef.current = null;
          }
          if (userId) {
            try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
          }
          setJobStatus(null);
          setIsGeneratingVideo(false);
          const friendly = formatUserFriendlyError("SERVER_RESTARTED");
          setRenderError(friendly);
          triggerAlert(
            friendly.title,
            `${friendly.reason}\n\n💡 ${friendly.action}`,
            "⚠️",
            "warning",
            () => { setRenderError(null); handleGenerateVideo(); },
            "🔄 Retry Video Generation",
            "Dismiss"
          );
        }
      }
    }, 2000);
  };

  const handleCancelGeneration = () => {
    const targetJobId = jobId;
    if (!targetJobId) {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
        pollIntervalRef.current = null;
      }
      setIsGeneratingVideo(false);
      setJobStatus(null);
      if (userId) {
        try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
      }
      return;
    }

    triggerAlert(
      "🛑 Cancel Video Generation?",
      "Are you sure you want to stop and cancel this video rendering? Current progress will be stopped immediately and server memory will be cleared for your next video.",
      "🛑",
      "warning",
      async () => {
        try {
          if (pollIntervalRef.current) {
            clearInterval(pollIntervalRef.current);
            pollIntervalRef.current = null;
          }
          await fetch(`${API_BASE}/cancel/${targetJobId}`, { method: 'POST' });
        } catch (e) {
          console.error("Cancel job error:", e);
        } finally {
          if (userId) {
            try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
          }
          setIsGeneratingVideo(false);
          setJobStatus(null);
          setJobId(null);
          setRenderError(null);
          triggerAlert(
            "✅ Video Cancelled",
            "Video generation was successfully cancelled. The server rendering engine has been cleaned and is ready for your next video!",
            "✅",
            "info"
          );
        }
      },
      "Yes, Cancel Video",
      "Keep Rendering"
    );
  };

  const handleProfilePicUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onloadend = async () => {
      const base64Image = reader.result;
      setSubStatus(prev => ({ ...prev, profile_pic: base64Image }));
      try {
        await fetch(`${API_BASE}/update-profile-pic`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ internal_id: userId, profile_pic: base64Image })
        });
      } catch (err) {
        console.error("Profile picture upload error:", err);
      }
    };
    reader.readAsDataURL(file);
  };

  const PLAN_RANKS = { short: 1, long: 2, combo: 3 };
  const PLAN_NAMES = { ultra: 'Ultra Cinematic (₹20)', short: 'Short Starter (₹50)', long: 'Long Master (₹100)', combo: 'Pro Combo (₹119)' };

  const executeCheckout = async (planType) => {
    if (isPaymentProcessing) return;
    try {
      setIsPaymentProcessing(true);
      const response = await fetch(`${API_BASE}/create-razorpay-order`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ internal_id: userId, plan_type: planType })
      });
      const orderData = await response.json();
      
      if (!response.ok) {
        setIsPaymentProcessing(false);
        triggerAlert("Order Creation Failed", orderData.detail || "Failed to create order.", "❌", "danger");
        return;
      }

      if (window.Razorpay && orderData.key_id) {
        const options = {
          key: orderData.key_id,
          amount: orderData.amount,
          currency: orderData.currency,
          name: "Cloxel AI Video Generator",
          description: `30 Days Membership (${planType.toUpperCase()})`,
          order_id: orderData.order_id,
          prefill: {
            name: "Cloxel User",
            email: "user@cloxel.com",
            contact: "9876543210"
          },
          handler: async function (res) {
            try {
              const verifyResp = await fetch(`${API_BASE}/verify-razorpay-payment`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  internal_id: userId,
                  plan_type: planType,
                  razorpay_order_id: res.razorpay_order_id,
                  razorpay_payment_id: res.razorpay_payment_id,
                  razorpay_signature: res.razorpay_signature
                })
              });
              
              const verifyData = await verifyResp.json();
              setIsPaymentProcessing(false);
              if (verifyResp.ok) {
                setShowPricingModal(false);
                setShowPaymentSuccessModal(true);
                fetchSubscriptionStatus();
                fetchAutoSchedule();
              } else {
                triggerAlert("Payment Verification Notice", verifyData.detail || verifyData.message || "Payment Verification Notice.", "ℹ️", "info");
                fetchSubscriptionStatus();
              }
            } catch (vErr) {
              setIsPaymentProcessing(false);
              triggerAlert("Verification Pending", "Payment received! Syncing your active subscription status...", "⏳", "info");
              fetchSubscriptionStatus();
            }
          },
          modal: {
            ondismiss: function () {
              setIsPaymentProcessing(false);
              triggerAlert("Payment Cancelled", "Transaction was cancelled.", "ℹ️", "info");
              fetchSubscriptionStatus();
            }
          }
        };

        const rzp = new window.Razorpay(options);
        rzp.open();
      } else {
        setIsPaymentProcessing(false);
        triggerAlert("Razorpay Notice", "Live Razorpay API Keys are not configured in Cloxel Server Environment. Please configure RAZORPAY_KEY_ID & RAZORPAY_KEY_SECRET.", "⚠️", "info");
      }
    } catch (err) {
      setIsPaymentProcessing(false);
      triggerAlert("Payment Error", "Payment processing error. Please try again.", "❌", "danger");
    }
  };

  const handleBuyPlan = async (planType) => {
    if (isPaymentProcessing) return;
    if (planType === 'ultra') {
      if (subStatus.has_active_ultra_subscription) {
        triggerAlert(
          "Ultra Mode Subscription Active",
          `⚠️ You already have an active Ultra Cinematic subscription.\n\nUltra Mode subscription can only be purchased once a month and will be available to renew after your current 30-day plan expires.`,
          "⚠️",
          "danger"
        );
        return;
      }
      executeCheckout('ultra');
      return;
    }
    if (subStatus.has_active_subscription) {
      const currRank = PLAN_RANKS[subStatus.plan_type] || 0;
      const newRank = PLAN_RANKS[planType] || 0;

      if (newRank < currRank) {
        triggerAlert(
          "Plan Downgrade Restricted",
          `You currently have an active high-tier plan (${PLAN_NAMES[subStatus.plan_type] || subStatus.plan_type.toUpperCase()}).\n\nYou cannot downgrade to ${PLAN_NAMES[planType]} until your current high-tier plan expires on ${subStatus.expires_at ? new Date(subStatus.expires_at).toLocaleDateString() : 'expiry'}.`,
          "⚠️",
          "danger"
        );
        return;
      } else if (newRank > currRank) {
        triggerAlert(
          "Upgrade Membership Notice",
          `Upgrading to ${PLAN_NAMES[planType]} will replace your current ${PLAN_NAMES[subStatus.plan_type]} plan and start a fresh 30-day high-tier subscription immediately!`,
          "🚀",
          "info",
          () => executeCheckout(planType),
          `Upgrade Now (₹${planType === 'combo' ? 119 : 100})`,
          "Cancel"
        );
        return;
      } else {
        triggerAlert(
          "Same Plan Duration Stacking",
          `You already have an active ${PLAN_NAMES[planType]} plan.\n\nPurchasing this plan again will stack and extend your active membership duration by an additional +30 days!`,
          "🔄",
          "info",
          () => executeCheckout(planType),
          "Proceed to Stack (+30 Days)",
          "Cancel"
        );
        return;
      }
    }
    executeCheckout(planType);
  };

  if (!userId) {
    return <Auth onLoginSuccess={handleLoginSuccess} />;
  }

  const isAutoScheduleActive = !!(autoSchedule?.schedule_enabled && ytStatus?.linked);

  const renderErrorNotice = renderError && !isGeneratingVideo ? (
    <div style={{
      marginTop: '1.5rem',
      textAlign: 'center',
      background: 'linear-gradient(180deg, rgba(239, 68, 68, 0.14) 0%, rgba(15, 23, 42, 0.9) 100%)',
      padding: '24px 20px',
      borderRadius: '16px',
      border: '1.5px solid rgba(239, 68, 68, 0.5)',
      boxShadow: '0 12px 35px rgba(239, 68, 68, 0.25)'
    }}>
      <div style={{ fontSize: '2.5rem', marginBottom: '8px' }}>⚠️</div>
      <h4 style={{ color: '#f87171', fontSize: '1.25rem', fontWeight: '800', marginBottom: '8px' }}>
        {renderError.title}
      </h4>
      <p style={{ color: '#fca5a5', fontSize: '0.94rem', lineHeight: '1.6', maxWidth: '640px', margin: '0 auto 14px auto' }}>
        {renderError.reason}
      </p>
      <div style={{
        background: 'rgba(0, 0, 0, 0.45)',
        padding: '10px 18px',
        borderRadius: '12px',
        display: 'inline-block',
        marginBottom: '18px',
        border: '1px solid rgba(255, 255, 255, 0.12)'
      }}>
        <span style={{ color: '#cbd5e1', fontSize: '0.86rem' }}>
          💡 <b>Suggested Action:</b> {renderError.action}
        </span>
      </div>
      <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }}>
        <button
          type="button"
          onClick={() => { setRenderError(null); handleGenerateVideo(); }}
          style={{
            background: 'linear-gradient(135deg, #a855f7 0%, #ec4899 100%)',
            color: '#ffffff',
            border: 'none',
            padding: '13px 28px',
            borderRadius: '12px',
            fontSize: '1rem',
            fontWeight: 'bold',
            cursor: 'pointer',
            boxShadow: '0 8px 25px rgba(168, 85, 247, 0.45)',
            display: 'inline-flex',
            alignItems: 'center',
            gap: '8px'
          }}
        >
          <span>🔄</span> Retry Video Generation
        </button>
        <button
          type="button"
          onClick={() => setRenderError(null)}
          style={{
            background: 'rgba(255, 255, 255, 0.08)',
            color: '#94a3b8',
            border: '1px solid rgba(255, 255, 255, 0.15)',
            padding: '13px 20px',
            borderRadius: '12px',
            fontSize: '0.95rem',
            cursor: 'pointer'
          }}
        >
          Dismiss
        </button>
      </div>
    </div>
  ) : null;

  return (
    <div className="app-container" style={{ paddingBottom: isTourActive ? '260px' : undefined }}>
      <header className="app-header">
        <div className="header-left">
          <button className="hamburger-btn" onClick={() => { setIsSidebarOpen(true); fetchSubscriptionStatus(); fetchYoutubeStatus(); }} title="Open Menu">
            ☰
          </button>
          <h1>Cloxel <span>AI Video Generator</span></h1>
        </div>
        <div className="header-right" id="tour-header-actions">
          <button 
            type="button"
            className="btn-tour-pill" 
            onClick={() => { setActiveTourType('main'); setTourStep(0); }}
            title="Interactive App Guide / Walkthrough"
          >
            <span className="btn-tour-pill-beacon" />
            <span className="btn-tour-pill-icon">
              <Compass size={16} strokeWidth={2.4} />
            </span>
            <span>App Guide</span>
          </button>
          {isAutoScheduleActive && (
            <div className="auto-upload-badge" style={{ background: 'rgba(34, 197, 94, 0.15)', border: '1px solid rgba(34, 197, 94, 0.4)', color: '#4ade80', padding: '5px 12px', borderRadius: '20px', fontSize: '0.8rem', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '6px', boxShadow: '0 0 12px rgba(34, 197, 94, 0.3)' }}>
              <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#22c55e', boxShadow: '0 0 8px #22c55e' }}></span>
              <span>Auto-Upload: 🟢 ACTIVE</span>
            </div>
          )}
          <div 
            onClick={toggleTheme}
            title={theme === 'pastel' ? 'Pastel Theme Active (Click to switch to Dark)' : 'Dark Theme Active (Click to switch to Pastel)'}
            style={{
              width: '54px',
              height: '28px',
              borderRadius: '9999px',
              padding: '2px',
              cursor: 'pointer',
              background: theme === 'pastel' ? 'linear-gradient(135deg, #a855f7 0%, #d946ef 100%)' : '#1e1b4b',
              border: theme === 'pastel' ? '2px solid #7e22ce' : '2px solid #38bdf8',
              boxShadow: theme === 'pastel' ? '0 0 10px rgba(168, 85, 247, 0.4)' : '0 0 10px rgba(56, 189, 248, 0.4)',
              display: 'flex',
              alignItems: 'center',
              position: 'relative',
              transition: 'all 0.3s ease',
              flexShrink: 0
            }}
          >
            <div 
              style={{
                width: '20px',
                height: '20px',
                borderRadius: '50%',
                background: '#ffffff',
                boxShadow: '0 2px 4px rgba(0, 0, 0, 0.3)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '0.7rem',
                transform: theme === 'pastel' ? 'translateX(26px)' : 'translateX(0px)',
                transition: 'transform 0.3s cubic-bezier(0.4, 0, 0.2, 1)'
              }}
            >
              {theme === 'pastel' ? '✨' : '🌙'}
            </div>
          </div>
          <button className="btn-upgrade-pill" onClick={() => openPricingModal()}>
            👑 Upgrade Plan
          </button>
          <button className="profile-pill-btn" onClick={() => { setIsSidebarOpen(true); fetchSubscriptionStatus(); fetchYoutubeStatus(); }} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            {subStatus?.profile_pic ? (
              <img src={subStatus.profile_pic} alt="User" style={{ width: '24px', height: '24px', borderRadius: '50%', objectFit: 'cover' }} />
            ) : (
              <span>👤</span>
            )}
            <span>{subStatus?.name ? subStatus.name.split(' ')[0] : 'Account'}</span>
          </button>
        </div>
      </header>

      <div className="dashboard">
        <main className="panel">
          <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px' }}><Clapperboard size={26} /> Script & Content Editor</h2>
          
          <div className="responsive-grid-2" id="tour-video-type">
            <div className="form-group">
              <label>Video Type</label>
              <div className="video-type-btn-group">
                <button 
                  className={`button ${videoType === 'short' ? 'primary' : 'secondary'}`}
                  onClick={() => {
                    setVideoType('short');
                    setAspectRatio('9:16');
                    if (duration > 55) setDuration(30);
                  }}
                  style={{ 
                    flex: 1, 
                    padding: '12px 10px',
                    background: videoType === 'short' 
                      ? 'linear-gradient(135deg, #a855f7 0%, #7e22ce 100%)' 
                      : (theme === 'pastel' ? 'rgba(255, 255, 255, 0.94)' : 'rgba(15, 23, 42, 0.6)'),
                    border: videoType === 'short' 
                      ? '2px solid #c084fc' 
                      : (theme === 'pastel' ? '2px solid #8b5cf6' : '1px solid rgba(255, 255, 255, 0.12)'),
                    color: videoType === 'short' 
                      ? '#ffffff' 
                      : (theme === 'pastel' ? '#581c87' : '#ffffff'),
                    fontWeight: '800',
                    borderRadius: '16px',
                    boxShadow: videoType === 'short' ? '0 4px 18px rgba(168, 85, 247, 0.45)' : 'none',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    fontSize: '0.9rem'
                  }}
                ><Smartphone size={16} /> Short</button>
                <button 
                  className={`button ${videoType === 'long' ? 'primary' : 'secondary'}`}
                  onClick={() => {
                    setVideoType('long');
                    setAspectRatio('16:9');
                    if (duration < 20) setDuration(60);
                  }}
                  style={{ 
                    flex: 1, 
                    padding: '12px 10px',
                    background: videoType === 'long' 
                      ? 'linear-gradient(135deg, #06b6d4 0%, #0284c7 100%)' 
                      : (theme === 'pastel' ? 'rgba(255, 255, 255, 0.94)' : 'rgba(15, 23, 42, 0.6)'),
                    border: videoType === 'long' 
                      ? '2px solid #38bdf8' 
                      : (theme === 'pastel' ? '2px solid #8b5cf6' : '1px solid rgba(255, 255, 255, 0.12)'),
                    color: videoType === 'long' 
                      ? '#ffffff' 
                      : (theme === 'pastel' ? '#581c87' : '#ffffff'),
                    fontWeight: '800',
                    borderRadius: '16px',
                    boxShadow: videoType === 'long' ? '0 4px 18px rgba(6, 182, 212, 0.45)' : 'none',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    fontSize: '0.9rem'
                  }}
                ><MonitorPlay size={16} /> Long</button>
                <button 
                  className={`button ${videoType === 'ultra' ? 'primary' : 'secondary'}`}
                  onClick={() => {
                    setVideoType('ultra');
                    setAspectRatio('16:9');
                    if (duration < 20) setDuration(60);
                  }}
                  style={{ 
                    flex: 1, 
                    padding: '12px 10px',
                    background: videoType === 'ultra' 
                      ? 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)' 
                      : (theme === 'pastel' ? 'rgba(255, 255, 255, 0.94)' : 'rgba(15, 23, 42, 0.6)'),
                    border: videoType === 'ultra' 
                      ? '2px solid #fbbf24' 
                      : (theme === 'pastel' ? '2px solid #8b5cf6' : '1px solid rgba(255, 255, 255, 0.12)'),
                    color: videoType === 'ultra' 
                      ? '#ffffff' 
                      : (theme === 'pastel' ? '#581c87' : '#ffffff'),
                    fontWeight: '800',
                    borderRadius: '16px',
                    boxShadow: videoType === 'ultra' ? '0 4px 18px rgba(245, 158, 11, 0.45)' : 'none',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    fontSize: '0.9rem'
                  }}
                ><Zap size={16} /> Ultra</button>
              </div>
            </div>
            <div className="form-group" id="tour-duration-category">
              <label>Target Duration</label>
              <CustomSelect 
                theme={theme}
                value={duration} 
                onChange={(val) => setDuration(Number(val))}
                options={videoType === 'short' ? [
                  { value: 10, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 10 Seconds</span> },
                  { value: 20, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 20 Seconds</span> },
                  { value: 30, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 30 Seconds</span> },
                  { value: 45, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 45 Seconds</span> },
                  { value: 55, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 55 Seconds</span> }
                ] : [
                  { value: 20, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 20 Seconds</span> },
                  { value: 30, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 30 Seconds</span> },
                  { value: 60, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 1 Minute</span> },
                  { value: 120, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 2 Minutes</span> },
                  { value: 180, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 3 Minutes</span> },
                  { value: 300, label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clock size={16} /> 5 Minutes</span> }
                ]}
              />
            </div>
          </div>

          {isAfterEffectEditorMode ? (
            /* Dedicated Ultra AI After Effects User-Video Editor */
            <div style={{
              background: 'linear-gradient(135deg, rgba(17, 24, 39, 0.78) 0%, rgba(30, 27, 75, 0.72) 100%)',
              border: '2px solid rgba(56, 189, 248, 0.4)',
              borderRadius: '20px',
              padding: '1.4rem',
              marginBottom: '1.5rem',
              boxShadow: '0 8px 32px rgba(56, 189, 248, 0.18)'
            }}>
              <div className="responsive-grid-2" style={{ marginBottom: '1.1rem', alignItems: 'flex-end' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                    <Clapperboard size={24} color="#38bdf8" />
                    <h3 style={{ margin: 0, fontSize: '1.15rem', color: '#fff', fontWeight: '800' }}>
                      Ultra AI After Effects Video Editor
                    </h3>
                  </div>
                  <p style={{ margin: 0, fontSize: '0.78rem', color: '#cbd5e1' }}>
                    Upload any raw video — AI generates unique After Effects cutouts, HUD overlays, GLSL transitions &amp; saves learned FX to your Vault
                  </p>
                </div>
                <div className="form-group" style={{ margin: 0 }}>
                  <label style={{ fontSize: '0.8rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>
                    Category / Niche (Switch anytime)
                  </label>
                  <CustomSelect
                    theme={theme}
                    value={category}
                    onChange={(val) => setCategory(val)}
                    options={ULTRA_CATEGORIES.map(cat => ({
                      value: cat,
                      label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Hash size={16} /> {cat.substring(cat.indexOf(' ') + 1)}</span>
                    }))}
                  />
                </div>
              </div>

              <div style={{ marginBottom: '1rem', background: 'rgba(15, 23, 42, 0.6)', padding: '14px', borderRadius: '14px', border: '1px solid rgba(56,189,248,0.25)' }}>
                <label style={{ display: 'block', fontSize: '0.88rem', fontWeight: '800', color: '#e2e8f0', marginBottom: '8px' }}>
                  1. Upload Your Video (.mp4, .mov, .mkv, .webm) *
                </label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
                  <label style={{
                    display: 'inline-flex', alignItems: 'center', gap: '8px',
                    padding: '10px 18px', borderRadius: '12px', cursor: isEditVideoUploading ? 'wait' : 'pointer',
                    background: 'linear-gradient(135deg, #0284c7, #6366f1)', color: '#fff', fontWeight: '800', fontSize: '0.86rem'
                  }}>
                    <Upload size={17} />
                    {isEditVideoUploading ? 'Uploading Video...' : (uploadedEditVideoPath ? 'Change Uploaded Video' : 'Choose Video File')}
                    <input
                      type="file"
                      accept="video/*,.mp4,.mov,.mkv,.webm,.avi"
                      style={{ display: 'none' }}
                      disabled={isEditVideoUploading}
                      onChange={(e) => e.target.files?.[0] && handleEditVideoUpload(e.target.files[0])}
                    />
                  </label>
                  {uploadedEditVideoPath && (
                    <span style={{ fontSize: '0.84rem', color: '#4ade80', fontWeight: '700' }}>
                      ✅ {uploadedEditVideoName} {uploadedEditVideoDur > 0 ? `(${uploadedEditVideoDur}s)` : ''}
                    </span>
                  )}
                </div>
              </div>

              <div className="responsive-grid-2" style={{ gap: '12px', marginBottom: '1rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>2. Edit Title / Vibe (Helps AI choose FX)</label>
                  <input
                    type="text"
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    placeholder="e.g. Supercar Night Run, Gym Hustle, Travel Vlog"
                    style={{ width: '100%', padding: '11px 13px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(56,189,248,0.35)', color: '#fff', fontSize: '0.88rem' }}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.8rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>3. Sentiment / Mood Style</label>
                  <select
                    value={songMood}
                    onChange={(e) => setSongMood(e.target.value)}
                    style={{ width: '100%', padding: '11px 13px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(168,85,247,0.35)', color: '#fff', fontSize: '0.88rem' }}
                  >
                    <option value="hustle">🔥 Hustle / Motivational</option>
                    <option value="phonk">⚡ Aggressive / Phonk / Car</option>
                    <option value="royal">👑 Royal / Epic / Hero</option>
                    <option value="romantic">💖 Romantic / Warm</option>
                    <option value="sad">🌧️ Sad / Moody / Emotional</option>
                    <option value="party">🪩 Party / Neon Club</option>
                    <option value="devotional">🙏 Devotional / Spiritual</option>
                  </select>
                </div>
              </div>

              <div className="responsive-grid-2" style={{ gap: '12px', marginBottom: '1rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Aspect Ratio</label>
                  <select
                    value={aspectRatio}
                    onChange={(e) => setAspectRatio(e.target.value)}
                    style={{ width: '100%', padding: '11px 13px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255,255,255,0.18)', color: '#fff', fontSize: '0.88rem' }}
                  >
                    <option value="16:9">16:9 Landscape (YouTube)</option>
                    <option value="9:16">9:16 Vertical (Shorts / Reels)</option>
                    <option value="1:1">1:1 Square</option>
                  </select>
                </div>
                <div>
                  <label style={{ fontSize: '0.8rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Optional On-Screen Cues / Headlines (One per line)</label>
                  <input
                    type="text"
                    value={fullScript}
                    onChange={(e) => setFullScript(e.target.value)}
                    placeholder="Optional punchlines or captions for scenes"
                    style={{ width: '100%', padding: '11px 13px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255,255,255,0.18)', color: '#fff', fontSize: '0.88rem' }}
                  />
                </div>
              </div>

              <button
                type="button"
                disabled={isGeneratingVideo}
                onClick={handleGenerateVideo}
                style={{
                  width: '100%',
                  background: 'linear-gradient(135deg, #0284c7 0%, #7c3aed 100%)',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '16px',
                  padding: '15px 24px',
                  fontWeight: '900',
                  fontSize: '1.05rem',
                  cursor: isGeneratingVideo ? 'not-allowed' : 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '10px'
                }}
              >
                <Layers size={20} />
                {isGeneratingVideo ? 'Editing Video With AI After Effects...' : '🎬 Edit Video With AI After Effects'}
              </button>
              {isGeneratingVideo && (
                <div style={{ marginTop: '12px', textAlign: 'center' }}>
                  <button
                    type="button"
                    onClick={handleCancelGeneration}
                    style={{
                      background: 'rgba(239, 68, 68, 0.14)', color: '#f87171', border: '1px solid rgba(239, 68, 68, 0.4)',
                      padding: '9px 22px', borderRadius: '12px', fontSize: '0.9rem', fontWeight: '700', cursor: 'pointer',
                      display: 'inline-flex', alignItems: 'center', gap: '8px'
                    }}
                  >
                    <Ban size={16} /> 🛑 Cancel Video Edit
                  </button>
                </div>
              )}
              {renderErrorNotice}
            </div>
          ) : isSongVideoMode ? (
            /* Dedicated Ultra Song Video Studio Dashboard */
            <div id="tour-song-video-studio" style={{
              background: 'linear-gradient(135deg, rgba(30, 27, 75, 0.6) 0%, rgba(15, 23, 42, 0.8) 100%)',
              border: '2px solid rgba(168, 85, 247, 0.35)',
              borderRadius: '20px',
              padding: '1.4rem',
              marginBottom: '1.5rem',
              boxShadow: '0 8px 32px rgba(168, 85, 247, 0.2)'
            }}>
              {/* Top Bar with Category Selector */}
              <div className="responsive-grid-2" style={{ marginBottom: '1.2rem', alignItems: 'flex-end' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                    <Music size={24} color="#ec4899" />
                    <h3 style={{ margin: 0, fontSize: '1.15rem', color: '#fff', fontWeight: '800' }}>
                      Ultra Song & Music Video Studio
                    </h3>
                  </div>
                  <p style={{ margin: 0, fontSize: '0.78rem', color: '#cbd5e1' }}>
                    Turn songs into viral videos with synced lyrics & choice of Stock Video Clips or 3D Photo Motion
                  </p>
                </div>
                <div className="form-group" style={{ margin: 0 }}>
                  <label style={{ fontSize: '0.8rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>
                    Category / Niche (Switch back anytime)
                  </label>
                  <CustomSelect 
                    theme={theme}
                    value={category} 
                    onChange={(val) => setCategory(val)}
                    options={ULTRA_CATEGORIES.map(cat => ({
                      value: cat,
                      label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Hash size={16} /> {cat.substring(cat.indexOf(' ') + 1)}</span>
                    }))}
                  />
                </div>
              </div>

              {/* Step 1: Song Audio Track Selection */}
              <div style={{ marginBottom: '1.2rem', background: 'rgba(15, 23, 42, 0.5)', padding: '14px', borderRadius: '14px', border: '1px solid rgba(255,255,255,0.08)' }}>
                <label style={{ display: 'block', fontSize: '0.88rem', fontWeight: '800', color: '#e2e8f0', marginBottom: '8px' }}>
                  1. Singer & Song Selection
                </label>
                <div className="responsive-grid-2" style={{ gap: '10px', margin: 0 }}>
                  <div>
                    <label style={{ fontSize: '0.78rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Singer / Artist Name *</label>
                    <input
                      type="text"
                      value={singerName}
                      onChange={(e) => setSingerName(e.target.value)}
                      placeholder="e.g. Darshan Raval, Arijit Singh, Sidhu Moose Wala"
                      style={{ width: '100%', padding: '11px 13px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.8)', border: '1px solid rgba(236, 72, 153, 0.4)', color: '#fff', fontSize: '0.88rem' }}
                    />
                  </div>
                  <div>
                    <label style={{ fontSize: '0.78rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Song Name / Track Title (Optional)</label>
                    <input
                      type="text"
                      value={songTitle}
                      onChange={(e) => setSongTitle(e.target.value)}
                      placeholder="e.g. Sirf Tum, Kesariya (Leave blank for artist's random hit)"
                      style={{ width: '100%', padding: '11px 13px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.8)', border: '1px solid rgba(168, 85, 247, 0.4)', color: '#fff', fontSize: '0.88rem' }}
                    />
                  </div>
                </div>
                <div style={{ fontSize: '0.74rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '6px', marginTop: '6px' }}>
                  <Sparkles size={14} color="#38bdf8" style={{ flexShrink: 0 }} />
                  <span>Agar song name likhenge to wahi specific gana uthayega. Agar khali chhodenge to is artist ka popular random song automatically download ho jayega!</span>
                </div>
              </div>

              {/* Step 2: Song Mood & Vibe Theme Category */}
              <div style={{ marginBottom: '1.2rem', background: 'rgba(15, 23, 42, 0.5)', padding: '14px', borderRadius: '14px', border: '1px solid rgba(255,255,255,0.08)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <label style={{ fontSize: '0.88rem', fontWeight: '800', color: '#e2e8f0', margin: 0 }}>
                    2. Song Mood & Category (HD Visuals & Filters Match)
                  </label>
                  <span style={{ fontSize: '0.74rem', color: '#ec4899', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '5px' }}>
                    <Palette size={14} color="#ec4899" /> Cinematic Color Grading Filters
                  </span>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '8px' }}>
                  {[
                    { id: 'romantic', label: 'Romantic / Love', desc: 'Sunset & Golden Hour', Icon: Heart, iconColor: '#f43f5e' },
                    { id: 'sad', label: 'Sad / Dard / Broken', desc: 'Rain & Dark Moody Noir', Icon: HeartCrack, iconColor: '#38bdf8' },
                    { id: 'party', label: 'Party / High Energy', desc: 'Neon Club & Bass Lasers', Icon: Zap, iconColor: '#facc15' },
                    { id: 'lofi', label: 'Lo-Fi / Chill Vibes', desc: 'Cozy Room & Night Stars', Icon: Moon, iconColor: '#a78bfa' },
                    { id: 'acoustic', label: 'Acoustic / Indie', desc: 'Nature & Misty Road', Icon: Music, iconColor: '#fb923c' },
                    { id: 'devotional', label: 'Devotional / Bhakti', desc: 'Golden Temple & Divine', Icon: Sun, iconColor: '#f59e0b' },
                    { id: 'phonk', label: 'Phonk / Funk / Drift', desc: 'Beat & Bass Reactive Shake', Icon: Flame, iconColor: '#ef4444' },
                  ].map(m => {
                    const MoodIcon = m.Icon;
                    return (
                      <button
                        key={m.id}
                        type="button"
                        onClick={() => {
                          setSongMood(m.id);
                          if (m.id === 'phonk') {
                            setSongVisualMode('beat');
                            setGenerationMode('ultra');
                            setPhonkVisualizerStyle('phonk_auto');
                          } else if (songVisualMode === 'beat') {
                            setPhonkVisualizerStyle(`${m.id}_auto`);
                          }
                        }}
                        style={{
                          padding: '10px 8px',
                          borderRadius: '12px',
                          border: songMood === m.id ? '2px solid #ec4899' : '1px solid rgba(255,255,255,0.1)',
                          background: songMood === m.id ? 'linear-gradient(135deg, rgba(236, 72, 153, 0.3) 0%, rgba(168, 85, 247, 0.3) 100%)' : 'rgba(15, 23, 42, 0.6)',
                          color: songMood === m.id ? '#fff' : '#cbd5e1',
                          cursor: 'pointer',
                          textAlign: 'center',
                          fontSize: '0.82rem',
                          fontWeight: songMood === m.id ? '800' : '600',
                          boxShadow: songMood === m.id ? '0 0 12px rgba(236, 72, 153, 0.4)' : 'none',
                          transition: 'all 0.15s ease'
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px' }}>
                          <MoodIcon size={15} color={songMood === m.id ? '#fff' : m.iconColor} />
                          <span>{m.label}</span>
                        </div>
                        <div style={{ fontSize: '0.68rem', color: songMood === m.id ? '#fbcfe8' : '#64748b', marginTop: '2px' }}>{m.desc}</div>
                      </button>
                    );
                  })}
                </div>
                <div style={{ fontSize: '0.74rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '6px', marginTop: '6px' }}>
                  {songMood === 'phonk' ? (
                    <>
                      <Flame size={14} color="#ef4444" style={{ flexShrink: 0 }} />
                      <span>Phonk / Funk Mode Active: 1 Single continuous visual (photo or looped video) with 808 Sub-Bass audio engine — bass ke hisab se camera shake aur beat zoom pump hoga!</span>
                    </>
                  ) : (
                    <>
                      <Sparkles size={14} color="#38bdf8" style={{ flexShrink: 0 }} />
                      <span>Is category ke anusaar background photos ka mood aur cinematic color filters (Teal & Orange, Moody Noir, Golden Glow, etc.) auto-apply honge!</span>
                    </>
                  )}
                </div>
              </div>

              {/* Step 3: Video Duration & Dynamic Scenes */}
              <div style={{ marginBottom: '1.2rem', background: 'rgba(15, 23, 42, 0.5)', padding: '14px', borderRadius: '14px', border: '1px solid rgba(255,255,255,0.08)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <label style={{ fontSize: '0.88rem', fontWeight: '800', color: '#e2e8f0', margin: 0 }}>
                    3. Video Duration & Scene Count (Song ke hisab se)
                  </label>
                  <span style={{ fontSize: '0.74rem', color: '#38bdf8', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '5px' }}>
                    {duration === 0 ? (
                      <>
                        <Music size={13} color="#38bdf8" /> Full Song Length
                      </>
                    ) : (
                      <>
                        <Clock size={13} color="#38bdf8" /> {duration}s (~{Math.max(4, Math.round(duration / 4))} Dynamic Scenes)
                      </>
                    )}
                  </span>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(105px, 1fr))', gap: '8px' }}>
                  {[
                    { val: 20, label: '20s (Status)', scenes: '5 Scenes' },
                    { val: 30, label: '30s (Reel/Short)', scenes: '8 Scenes' },
                    { val: 45, label: '45s (Extended)', scenes: '11 Scenes' },
                    { val: 60, label: '60s (1 Min)', scenes: '15 Scenes' },
                    { val: 90, label: '90s (Extended)', scenes: '22 Scenes' },
                    { val: 0, label: 'Full Song', scenes: 'Auto-Sync', icon: Music },
                  ].map(opt => {
                    const OptIcon = opt.icon;
                    return (
                      <button
                        key={opt.val}
                        type="button"
                        onClick={() => setDuration(opt.val)}
                        style={{
                          padding: '10px 6px',
                          borderRadius: '12px',
                          border: duration === opt.val ? '2px solid #a855f7' : '1px solid rgba(255,255,255,0.1)',
                          background: duration === opt.val ? 'linear-gradient(135deg, rgba(168, 85, 247, 0.3) 0%, rgba(236, 72, 153, 0.3) 100%)' : 'rgba(15, 23, 42, 0.6)',
                          color: duration === opt.val ? '#fff' : '#cbd5e1',
                          cursor: 'pointer',
                          textAlign: 'center',
                          fontSize: '0.82rem',
                          fontWeight: duration === opt.val ? '800' : '600',
                          boxShadow: duration === opt.val ? '0 0 12px rgba(168, 85, 247, 0.4)' : 'none',
                          transition: 'all 0.15s ease'
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '5px' }}>
                          {OptIcon && <OptIcon size={14} color={duration === opt.val ? '#fff' : '#c084fc'} />}
                          <span>{opt.label}</span>
                        </div>
                        <div style={{ fontSize: '0.68rem', color: duration === opt.val ? '#fbcfe8' : '#64748b', marginTop: '2px' }}>{opt.scenes}</div>
                      </button>
                    );
                  })}
                </div>
                <div style={{ fontSize: '0.74rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '6px', marginTop: '6px' }}>
                  <Sparkles size={14} color="#38bdf8" style={{ flexShrink: 0 }} />
                  <span>Gana jitna lamba hoga, system automatically har ~4 second me fresh dynamic scene & unique title visual lagayega!</span>
                </div>
              </div>

              {/* Step 4: Visual Creation Choice */}
              <div style={{ marginBottom: '1.2rem', background: 'rgba(15, 23, 42, 0.5)', padding: '14px', borderRadius: '14px', border: '1px solid rgba(255,255,255,0.08)' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.88rem', fontWeight: '800', color: '#e2e8f0', marginBottom: '8px' }}>
                  4. Visual Creation Mode {songMood === 'phonk' ? (
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', color: '#f43f5e' }}>
                      (<Flame size={14} color="#f43f5e" /> Phonk Beat & Bass Engine Active)
                    </span>
                  ) : '(Video Clips vs Motion Photos vs Simple Beat)'}
                </label>

                {songMood === 'phonk' ? (
                  /* Phonk Mode: Photo Visualizer vs Video Simple Visualization */
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '12px' }}>
                    <button
                      type="button"
                      onClick={() => {
                        setSongVisualMode('beat');
                        setBeatBgType('photo');
                        setGenerationMode('ultra');
                        setPhonkVisualizerStyle(`${songMood}_auto`);
                      }}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '14px',
                        border: (songVisualMode === 'beat' && beatBgType === 'photo') ? '2px solid #a855f7' : '1px solid rgba(255,255,255,0.12)',
                        background: (songVisualMode === 'beat' && beatBgType === 'photo') ? 'linear-gradient(135deg, rgba(168, 85, 247, 0.25) 0%, rgba(236, 72, 153, 0.4) 100%)' : 'rgba(15, 23, 42, 0.6)',
                        color: '#fff',
                        cursor: 'pointer',
                        textAlign: 'left',
                        boxShadow: (songVisualMode === 'beat' && beatBgType === 'photo') ? '0 4px 16px rgba(168, 85, 247, 0.35)' : 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '800', fontSize: '0.92rem', color: '#c084fc', marginBottom: '4px' }}>
                        <Activity size={18} /> Simple Beat Visualizer
                      </div>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.3' }}>
                        Pinterest 4K JDM / Anime Photo BG + Center Logo + 808 Sub-Bass Reactor shake.
                      </div>
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        setSongVisualMode('video_beat');
                        setBeatBgType('video');
                        setGenerationMode('ultra');
                        setPhonkVisualizerStyle(`${songMood}_auto`);
                      }}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '14px',
                        border: (songVisualMode === 'video_beat' || (songVisualMode === 'beat' && beatBgType === 'video')) ? '2px solid #ec4899' : '1px solid rgba(255,255,255,0.12)',
                        background: (songVisualMode === 'video_beat' || (songVisualMode === 'beat' && beatBgType === 'video')) ? 'linear-gradient(135deg, rgba(236, 72, 153, 0.25) 0%, rgba(168, 85, 247, 0.4) 100%)' : 'rgba(15, 23, 42, 0.6)',
                        color: '#fff',
                        cursor: 'pointer',
                        textAlign: 'left',
                        boxShadow: (songVisualMode === 'video_beat' || (songVisualMode === 'beat' && beatBgType === 'video')) ? '0 4px 16px rgba(236, 72, 153, 0.35)' : 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '800', fontSize: '0.92rem', color: '#f472b6', marginBottom: '4px' }}>
                        <Film size={18} /> Video Simple Visualization
                      </div>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.3' }}>
                        Pinterest 4K Graphic Cartoon Anime Video in background + Center Logo + 808 Sub-Bass Reactor.
                      </div>
                    </button>
                  </div>
                ) : (
                  /* Non-Phonk Moods: 4 Options (Stock Video Clips, Ultra 3D Photo Motion, Simple Beat Visualizer, Video Simple Visualization) */
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '12px' }}>
                    <button
                      type="button"
                      onClick={() => {
                        setSongVisualMode('video');
                        setGenerationMode('standard');
                      }}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '14px',
                        border: songVisualMode === 'video' ? '2px solid #38bdf8' : '1px solid rgba(255,255,255,0.12)',
                        background: songVisualMode === 'video' ? 'linear-gradient(135deg, rgba(56, 189, 248, 0.25) 0%, rgba(14, 165, 233, 0.4) 100%)' : 'rgba(15, 23, 42, 0.6)',
                        color: '#fff',
                        cursor: 'pointer',
                        textAlign: 'left',
                        boxShadow: songVisualMode === 'video' ? '0 4px 16px rgba(56, 189, 248, 0.35)' : 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '800', fontSize: '0.92rem', color: '#38bdf8', marginBottom: '4px' }}>
                        <Film size={18} /> Stock Video Clips
                      </div>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.3' }}>
                        Pexels 4K/HD aesthetic video clips synced with song lyrics & rhythm.
                      </div>
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        setSongVisualMode('motion');
                        setGenerationMode('ultra');
                      }}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '14px',
                        border: songVisualMode === 'motion' ? '2px solid #f59e0b' : '1px solid rgba(255,255,255,0.12)',
                        background: songVisualMode === 'motion' ? 'linear-gradient(135deg, rgba(245, 158, 11, 0.25) 0%, rgba(217, 119, 6, 0.4) 100%)' : 'rgba(15, 23, 42, 0.6)',
                        color: '#fff',
                        cursor: 'pointer',
                        textAlign: 'left',
                        boxShadow: songVisualMode === 'motion' ? '0 4px 16px rgba(245, 158, 11, 0.35)' : 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '800', fontSize: '0.92rem', color: '#fbbf24', marginBottom: '4px' }}>
                        <Sparkles size={18} /> Ultra 3D Photo Motion
                      </div>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.3' }}>
                        High-res aesthetic photos with cinematic cuts, light flashes, zoom/pan & motion.
                      </div>
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        setSongVisualMode('beat');
                        setBeatBgType('photo');
                        setGenerationMode('ultra');
                        setPhonkVisualizerStyle(`${songMood}_auto`);
                      }}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '14px',
                        border: (songVisualMode === 'beat' && beatBgType === 'photo') ? '2px solid #a855f7' : '1px solid rgba(255,255,255,0.12)',
                        background: (songVisualMode === 'beat' && beatBgType === 'photo') ? 'linear-gradient(135deg, rgba(168, 85, 247, 0.25) 0%, rgba(236, 72, 153, 0.4) 100%)' : 'rgba(15, 23, 42, 0.6)',
                        color: '#fff',
                        cursor: 'pointer',
                        textAlign: 'left',
                        boxShadow: (songVisualMode === 'beat' && beatBgType === 'photo') ? '0 4px 16px rgba(168, 85, 247, 0.35)' : 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '800', fontSize: '0.92rem', color: '#c084fc', marginBottom: '4px' }}>
                        <Activity size={18} /> Simple Beat Visualizer
                      </div>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.3' }}>
                        Continuous beat & bass reactor (Photo BG + Center Logo) from Pinterest HD visuals.
                      </div>
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        setSongVisualMode('video_beat');
                        setBeatBgType('video');
                        setGenerationMode('ultra');
                        setPhonkVisualizerStyle(`${songMood}_auto`);
                      }}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '14px',
                        border: (songVisualMode === 'video_beat' || (songVisualMode === 'beat' && beatBgType === 'video')) ? '2px solid #ec4899' : '1px solid rgba(255,255,255,0.12)',
                        background: (songVisualMode === 'video_beat' || (songVisualMode === 'beat' && beatBgType === 'video')) ? 'linear-gradient(135deg, rgba(236, 72, 153, 0.25) 0%, rgba(168, 85, 247, 0.4) 100%)' : 'rgba(15, 23, 42, 0.6)',
                        color: '#fff',
                        cursor: 'pointer',
                        textAlign: 'left',
                        boxShadow: (songVisualMode === 'video_beat' || (songVisualMode === 'beat' && beatBgType === 'video')) ? '0 4px 16px rgba(236, 72, 153, 0.35)' : 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '800', fontSize: '0.92rem', color: '#f472b6', marginBottom: '4px' }}>
                        <Film size={18} /> Video Simple Visualization
                      </div>
                      <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.3' }}>
                        Graphic Cartoon Anime Video Loop in background + Center Logo + Audio Beat Reactor FX.
                      </div>
                    </button>
                  </div>
                )}
              </div>

              {/* Audio Beat Reactor & Visualizer Overlay Studio (Visible when Simple Beat mode, Video Simple Visualization or Phonk mood is active) */}
              {(songMood === 'phonk' || songVisualMode === 'beat' || songVisualMode === 'video_beat') && (
                <div style={{
                  marginBottom: '1.2rem',
                  background: 'linear-gradient(135deg, rgba(15, 23, 42, 0.95) 0%, rgba(24, 15, 45, 0.95) 100%)',
                  padding: '16px',
                  borderRadius: '16px',
                  border: '1.5px solid rgba(168, 85, 247, 0.45)',
                  boxShadow: '0 0 25px rgba(168, 85, 247, 0.2)'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{ display: 'flex', alignItems: 'center' }}>
                        {(songVisualMode === 'beat' || songVisualMode === 'video_beat') ? <Activity size={22} color="#c084fc" /> : <Flame size={22} color="#00f2fe" />}
                      </span>
                      <div>
                        <div style={{ fontSize: '0.94rem', fontWeight: '900', color: (songVisualMode === 'beat' || songVisualMode === 'video_beat') ? '#c084fc' : '#00f2fe', letterSpacing: '0.3px' }}>
                          {(MOOD_VISUALIZER_INFO[songMood] || {}).title || 'Audio Beat Reactor & Visualizer Studio'}
                        </div>
                        <div style={{ fontSize: '0.73rem', color: '#94a3b8' }}>
                          {(MOOD_VISUALIZER_INFO[songMood] || {}).desc || 'Center Emblem Logo + Beat Reactor audio engine!'}
                        </div>
                      </div>
                    </div>
                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      background: 'rgba(168, 85, 247, 0.15)',
                      border: '1px solid rgba(168, 85, 247, 0.4)',
                      padding: '4px 10px',
                      borderRadius: '20px'
                    }}>
                      <span style={{ fontSize: '0.7rem', color: '#cbd5e1', fontWeight: '600' }}>Active Style:</span>
                      <span style={{ fontSize: '0.74rem', color: '#c084fc', fontWeight: '800', display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <Sparkles size={12} color="#c084fc" />
                        {((PHONK_VISUALIZER_PRESETS.find(p => p.id === phonkVisualizerStyle) || {}).name || 'Auto Mood Match').replace(/^[\p{Extended_Pictographic}\uFE0F\u200D\s]+/u, '')}
                      </span>
                    </div>
                  </div>

                  {/* Pinterest Auto-Visuals Notice (No user upload needed) */}
                  <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '10px',
                    background: 'rgba(2, 6, 23, 0.65)',
                    padding: '10px 14px',
                    borderRadius: '12px',
                    border: '1px solid rgba(168, 85, 247, 0.3)',
                    marginBottom: '14px',
                    fontSize: '0.78rem',
                    color: '#e2e8f0'
                  }}>
                    <Compass size={20} color="#c084fc" style={{ flexShrink: 0 }} />
                    <div>
                      <span style={{ fontWeight: '800', color: '#c084fc' }}>Pinterest 4K HD Visuals Active:</span>{' '}
                      Background visual aur center emblem logo Pinterest se <b>{songMood.toUpperCase()}</b> mood ke anusaar automatically Graphic Cartoon / Anime HD quality me fetch honge!
                    </div>
                  </div>

                  {/* Category Status & Search Bar */}
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                    <div style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '6px 14px',
                      borderRadius: '20px',
                      background: 'linear-gradient(135deg, rgba(168, 85, 247, 0.25) 0%, rgba(236, 72, 153, 0.25) 100%)',
                      border: '1.5px solid #c084fc',
                      color: '#fff',
                      fontSize: '0.78rem',
                      fontWeight: '800'
                    }}>
                      <Layers size={14} color="#f472b6" />
                      <span>Filtered To:</span>
                      <span style={{ color: '#f472b6', textTransform: 'uppercase' }}>{songMood} MOOD</span>
                      <span style={{ fontSize: '0.7rem', color: '#cbd5e1', fontWeight: '600' }}>
                        ({PHONK_VISUALIZER_PRESETS.filter(p => p.category === songMood).length} Unique Curated Styles)
                      </span>
                    </div>

                    <div style={{ fontSize: '0.72rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <Dices size={14} color="#c084fc" />
                      <span><b>Auto Default:</b> Gaane ke hisaab se random unique core auto-pick hoga!</span>
                    </div>
                  </div>

                  {/* Quick Search */}
                  <div style={{ marginBottom: '10px' }}>
                    <input
                      type="text"
                      placeholder={`Search ${songMood.toUpperCase()} presets (e.g. ${songMood === 'romantic' ? 'heart, rose, starlight' : songMood === 'sad' ? 'rain, tear, broken' : songMood === 'devotional' ? 'chakra, diya, bell' : songMood === 'lofi' ? 'vinyl, stars, cafe' : songMood === 'party' ? 'laser, shockwave, plasma' : songMood === 'acoustic' ? 'guitar, ember, dewdrop' : 'trap, drift, 808'})...`}
                      value={phonkVisSearch}
                      onChange={e => setPhonkVisSearch(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '8px 12px',
                        background: 'rgba(15, 23, 42, 0.7)',
                        border: '1px solid rgba(255, 255, 255, 0.1)',
                        borderRadius: '10px',
                        color: '#f8fafc',
                        fontSize: '0.78rem',
                        outline: 'none',
                        boxSizing: 'border-box'
                      }}
                    />
                  </div>

                  {/* Visualizer Presets Grid (Mood-Exclusive Unique Curated FX) */}
                  <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fill, minmax(185px, 1fr))',
                    gap: '8px',
                    maxHeight: '270px',
                    overflowY: 'auto',
                    paddingRight: '4px',
                    scrollbarWidth: 'thin'
                  }}>
                    {PHONK_VISUALIZER_PRESETS
                      .filter(p => p.category === songMood)
                      .filter(p => {
                        if (phonkVisSearch.trim()) {
                          const q = phonkVisSearch.toLowerCase().trim();
                          return p.name.toLowerCase().includes(q) || p.desc.toLowerCase().includes(q) || (p.tag && p.tag.toLowerCase().includes(q));
                        }
                        return true;
                      })
                      .map(p => {
                        const isSelected = phonkVisualizerStyle === p.id;
                        const cardCol = p.col || '#00f2fe';
                        return (
                          <div
                            key={p.id}
                            onClick={() => setPhonkVisualizerStyle(p.id)}
                            style={{
                              padding: '10px 10px',
                              borderRadius: '12px',
                              border: isSelected ? `2px solid ${cardCol}` : '1px solid rgba(255,255,255,0.08)',
                              background: isSelected
                                ? `linear-gradient(135deg, ${cardCol}33 0%, rgba(168, 85, 247, 0.25) 100%)`
                                : 'rgba(15, 23, 42, 0.65)',
                              color: isSelected ? '#fff' : '#cbd5e1',
                              cursor: 'pointer',
                              display: 'flex',
                              flexDirection: 'column',
                              justifyContent: 'space-between',
                              boxShadow: isSelected ? `0 0 14px ${cardCol}44` : 'none',
                              transition: 'all 0.15s ease',
                              minHeight: '70px'
                            }}
                          >
                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '4px', marginBottom: '4px' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', fontWeight: isSelected ? '800' : '700', color: isSelected ? '#fff' : '#e2e8f0', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                                {songMood === 'romantic' && <Heart size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                {songMood === 'sad' && <HeartCrack size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                {songMood === 'devotional' && <Sun size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                {songMood === 'lofi' && <Moon size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                {songMood === 'party' && <Zap size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                {songMood === 'acoustic' && <Music size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                {songMood === 'phonk' && <Flame size={13} color={cardCol} style={{ flexShrink: 0 }} />}
                                <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>
                                  {p.name.replace(/^[\p{Extended_Pictographic}\uFE0F\u200D\s]+/u, '')}
                                </span>
                              </div>
                              {p.tag && (
                                <span style={{
                                  fontSize: '0.58rem',
                                  fontWeight: '900',
                                  padding: '2px 5px',
                                  borderRadius: '6px',
                                  background: p.tag.includes('AUTO') ? 'rgba(168, 85, 247, 0.35)' : 'rgba(236, 72, 153, 0.3)',
                                  color: p.tag.includes('AUTO') ? '#c084fc' : '#f472b6',
                                  letterSpacing: '0.5px'
                                }}>
                                  {p.tag}
                                </span>
                              )}
                            </div>
                            <div style={{ fontSize: '0.66rem', color: isSelected ? '#e2e8f0' : '#94a3b8', lineHeight: '1.25' }}>
                              {p.desc}
                            </div>
                          </div>
                        );
                      })}
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '10px', fontSize: '0.72rem', color: '#94a3b8' }}>
                    <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <Sparkles size={13} color="#c084fc" />
                      <span><b>Pinterest HD Visuals:</b> Background visual aur center emblem logo Pinterest se <b>{songMood.toUpperCase()}</b> mood ke Graphic Cartoon / Anime visuals automatically fetch honge.</span>
                    </span>
                    <span style={{ color: '#c084fc', fontWeight: 'bold' }}>
                      {PHONK_VISUALIZER_PRESETS.filter(p => p.category === songMood).length} Unique Curated FX (Zero Duplicates)
                    </span>
                  </div>
                </div>
              )}


              {/* Step 5 & 6: Typography & Song Lyrics (Active only in Standard / Motion Video Modes; Bypassed in Clean Beat Visualizer & Phonk) */}
              {!(songMood === 'phonk' || songVisualMode === 'beat') ? (
                <>
                  {/* Step 5: Typography & Multi-Font Style */}
                  <div style={{ marginBottom: '1.2rem', background: 'rgba(15, 23, 42, 0.5)', padding: '14px', borderRadius: '14px', border: '1px solid rgba(255,255,255,0.08)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <label style={{ fontSize: '0.88rem', fontWeight: '800', color: '#e2e8f0', margin: 0 }}>
                        5. Typography & Multi-Font Engine (5+ Fonts & Typewriter Printer)
                      </label>
                      <span style={{ fontSize: '0.74rem', color: '#38bdf8', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '5px' }}>
                        <Scroll size={14} color="#38bdf8" /> Typewriter Printer Animation Active
                      </span>
                    </div>
                    <div className="responsive-grid-2" style={{ gap: '10px' }}>
                      <div>
                        <label style={{ fontSize: '0.78rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Primary Font Vibe</label>
                        <CustomSelect
                          theme={theme}
                          value={fontName}
                          onChange={(val) => setFontName(val)}
                          options={(fontList && fontList.length > 0 ? fontList : ['Arial.ttf']).map(font => {
                            const isHindi = font.toLowerCase().startsWith('ams ') || font.toLowerCase().includes('devanagari');
                            const clean = font.replace(/\.[^/.]+$/, '');
                            return {
                              value: font,
                              label: isHindi ? `${clean} (Hindi / AMS)` : clean,
                              fontFamily: clean
                            };
                          })}
                        />
                      </div>
                      <div>
                        <label style={{ fontSize: '0.78rem', color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Primary Lyrics Accent Glow</label>
                        <CustomSelect
                          theme={theme}
                          value={fontColor}
                          onChange={(val) => setFontColor(val)}
                          options={[
                            { value: 'yellow', label: '🌟 Vibrant Neon Yellow' },
                            { value: 'white', label: '🤍 Minimal Clean White' },
                            { value: 'cyan', label: '💎 Cyberpunk Cyan Blue' },
                            { value: 'pink', label: '🌸 Hot Pink Glow' },
                            { value: 'gold', label: '👑 Luxury Royal Gold' }
                          ]}
                        />
                      </div>
                    </div>
                    <div style={{ fontSize: '0.74rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '5px', marginTop: '6px' }}>
                      <Sparkles size={13} color="#38bdf8" style={{ flexShrink: 0 }} />
                      <span>Ek hi video me automatically 5+ premium fonts (Mukta, Kalam, Yatra One, Devanagari, Rozha, Bebas) typewriter printer effect aur dynamic locations par chalenge!</span>
                    </div>
                  </div>

                  {/* Step 6: Optional Song Lyrics Input */}
                  <div style={{ marginBottom: '1.4rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                      <label style={{ fontSize: '0.85rem', fontWeight: '800', color: '#e2e8f0' }}>
                        6. Song Lyrics / Hook Lines (Optional)
                      </label>
                      <span style={{ fontSize: '0.74rem', color: '#a855f7' }}>
                        Khali chhodne par exact synced lyrics auto-detect ho kar type honge!
                      </span>
                    </div>
                    <textarea
                      rows={4}
                      value={songLyrics}
                      onChange={(e) => setSongLyrics(e.target.value)}
                      placeholder="Paste custom lyrics or hook lines here (1 line = 1 scene)... Or leave blank to auto-detect!"
                      style={{ width: '100%', padding: '10px 14px', borderRadius: '12px', background: 'rgba(15, 23, 42, 0.8)', border: '1px solid rgba(255,255,255,0.12)', color: '#fff', fontSize: '0.85rem' }}
                    />
                  </div>
                </>
              ) : (
                <div style={{
                  marginBottom: '1.4rem',
                  padding: '14px 18px',
                  borderRadius: '14px',
                  background: 'linear-gradient(135deg, rgba(168, 85, 247, 0.15) 0%, rgba(236, 72, 153, 0.1) 100%)',
                  border: '1.5px solid rgba(168, 85, 247, 0.35)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '14px'
                }}>
                  <Activity size={26} color="#c084fc" style={{ flexShrink: 0 }} />
                  <div>
                    <div style={{ fontSize: '0.92rem', fontWeight: '800', color: '#c084fc', marginBottom: '2px' }}>
                      Clean Beat Visualizer Active (Zero Screen Lyrics Mode)
                    </div>
                    <div style={{ fontSize: '0.78rem', color: '#cbd5e1', lineHeight: '1.4' }}>
                      {songMood === 'phonk' ? 'Phonk / Funk' : `${songMood.toUpperCase()} Simple Beat`} mode me video par koi lyrics text print nahi honge. Screen par Pinterest HD aesthetic background, center emblem logo aur dynamic audio beat reactor FX 100% clean aur cinematic rahenge!
                    </div>
                  </div>
                </div>
              )}

              {/* Studio Generate Video Action Button */}
              <div>
                <button
                  type="button"
                  className="button"
                  onClick={handleGenerateVideo}
                  disabled={isGeneratingVideo}
                  style={{
                    width: '100%',
                    background: 'linear-gradient(135deg, #ec4899 0%, #8b5cf6 50%, #3b82f6 100%)',
                    color: '#ffffff',
                    border: 'none',
                    borderRadius: '16px',
                    padding: '15px 24px',
                    fontWeight: '900',
                    fontSize: '1.05rem',
                    boxShadow: '0 8px 25px rgba(236, 72, 153, 0.45)',
                    cursor: isGeneratingVideo ? 'not-allowed' : 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '10px'
                  }}
                >
                  <Music size={22} />
                  🚀 Create Ultra Song Video
                </button>
                {isGeneratingVideo && (
                  <div style={{ marginTop: '12px', textAlign: 'center' }}>
                    <button
                      type="button"
                      onClick={handleCancelGeneration}
                      style={{
                        background: 'rgba(239, 68, 68, 0.14)',
                        color: '#f87171',
                        border: '1px solid rgba(239, 68, 68, 0.4)',
                        padding: '9px 22px',
                        borderRadius: '12px',
                        fontSize: '0.9rem',
                        fontWeight: '700',
                        cursor: 'pointer',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '8px',
                        boxShadow: '0 4px 15px rgba(239, 68, 68, 0.15)'
                      }}
                    >
                      <Ban size={16} /> 🛑 Cancel Song Video
                    </button>
                  </div>
                )}
                {renderErrorNotice}
              </div>
            </div>
          ) : (isBlenderSongVideoMode || isCartoonBlender3DMaintenance) ? (
            /* Open 3D Blender Studio Dashboard (Explainer/Story 3D OR Blender Song 3D — Client GPU Rendered) */
            <div style={{
              background: 'linear-gradient(135deg, rgba(30, 27, 75, 0.82) 0%, rgba(15, 23, 42, 0.94) 100%)',
              border: '2px solid rgba(245, 158, 11, 0.45)',
              borderRadius: '20px',
              padding: '1.6rem',
              marginBottom: '1.5rem',
              boxShadow: '0 10px 34px rgba(245, 158, 11, 0.14)'
            }}>
              <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '12px', marginBottom: '1.25rem' }}>
                <div>
                  <h3 style={{ margin: 0, fontSize: '1.25rem', color: '#fbbf24', fontWeight: 800 }}>
                    {isBlenderSongVideoMode ? '🎶 Blender 3D Song Studio (Your GPU)' : '🎬 Blender 3D Story & Explainer Studio (Your GPU)'}
                  </h3>
                  <p style={{ margin: '4px 0 0 0', fontSize: '0.82rem', color: '#cbd5e1' }}>
                    Powered by Gemini AI Director + Studied 3D Cluster Rules • Rendered live on your Device GPU
                  </p>
                </div>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <button
                    type="button"
                    onClick={() => setCategory('🎬 3D Cartoon Blender New')}
                    style={{
                      padding: '8px 14px', borderRadius: '10px', fontWeight: 700, fontSize: '0.82rem', cursor: 'pointer',
                      border: !isBlenderSongVideoMode ? '2px solid #fbbf24' : '1px solid rgba(255,255,255,0.18)',
                      background: !isBlenderSongVideoMode ? 'rgba(251, 191, 36, 0.18)' : 'rgba(255,255,255,0.05)',
                      color: !isBlenderSongVideoMode ? '#fde68a' : '#cbd5e1'
                    }}
                  >
                    🎬 Explainer / Story
                  </button>
                  <button
                    type="button"
                    onClick={() => setCategory('🎬 Blender Song Video')}
                    style={{
                      padding: '8px 14px', borderRadius: '10px', fontWeight: 700, fontSize: '0.82rem', cursor: 'pointer',
                      border: isBlenderSongVideoMode ? '2px solid #f472b6' : '1px solid rgba(255,255,255,0.18)',
                      background: isBlenderSongVideoMode ? 'rgba(244, 114, 182, 0.20)' : 'rgba(255,255,255,0.05)',
                      color: isBlenderSongVideoMode ? '#fbcfe8' : '#cbd5e1'
                    }}
                  >
                    🎶 Song Video
                  </button>
                </div>
              </div>

              {isBlenderSongVideoMode ? (
                <div style={{ display: 'grid', gap: '14px' }}>
                  <div style={{ fontSize: '0.82rem', color: '#fbcfe8', fontWeight: 600 }}>
                    Choose at least 1 Song Input: YouTube Song Link, Singer/Song Name (auto-picks random hit if only singer given), OR Upload MP3/WAV
                  </div>
                  <div className="responsive-grid-2">
                    <div className="form-group" style={{ marginBottom: 0 }}>
                      <label>🔗 YouTube Song Link</label>
                      <input
                        type="text"
                        placeholder="https://youtu.be/..."
                        value={songUrl}
                        onChange={(e) => setSongUrl(e.target.value)}
                      />
                    </div>
                    <div className="form-group" style={{ marginBottom: 0 }}>
                      <label>🎙️ Singer Name (Required if no link/upload)</label>
                      <input
                        type="text"
                        placeholder="e.g. Arijit Singh, Rapperiya Baalam..."
                        value={singerName}
                        onChange={(e) => setSingerName(e.target.value)}
                      />
                    </div>
                  </div>
                  <div className="responsive-grid-2">
                    <div className="form-group" style={{ marginBottom: 0 }}>
                      <label>🎵 Song Name (Optional — blank = random hit of singer)</label>
                      <input
                        type="text"
                        placeholder="Leave blank for random hit song..."
                        value={songTitle}
                        onChange={(e) => setSongTitle(e.target.value)}
                      />
                    </div>
                    <div className="form-group" style={{ marginBottom: 0 }}>
                      <label>📤 Or Upload Song Audio (.mp3 / .wav / .m4a)</label>
                      <input type="file" accept=".mp3,.wav,.m4a,.aac,.ogg" onChange={handleAudioFileUpload} />
                      {isAudioUploading && <small style={{ color: '#fbbf24' }}>Uploading audio...</small>}
                      {uploadedAudioPath && !isAudioUploading && <small style={{ color: '#4ade80' }}>✅ Audio ready: {uploadedAudioFile?.name}</small>}
                    </div>
                  </div>
                  <div className="form-group" style={{ marginBottom: 0 }}>
                    <label>📝 Song Lyrics / Scene Hints (Optional — Gemini auto-choreographs 3D beats)</label>
                    <textarea
                      rows="3"
                      placeholder="Optional lyrics lines (each line = 1 3D beat scene)..."
                      value={songLyrics}
                      onChange={(e) => setSongLyrics(e.target.value)}
                    />
                  </div>
                </div>
              ) : (
                <div style={{ display: 'grid', gap: '14px' }}>
                  <div style={{ fontSize: '0.82rem', color: '#fde68a', fontWeight: 600 }}>
                    Choose at least 1 Story Input: Write Script/Topic, Paste YouTube Video Link (extracts voice), OR Upload Voiceover Audio
                  </div>
                  <div className="responsive-grid-2">
                    <div className="form-group" style={{ marginBottom: 0 }}>
                      <label>📝 Topic / Title</label>
                      <input
                        type="text"
                        placeholder="e.g. Maharana Pratap Haldighati Story..."
                        value={topic}
                        onChange={(e) => setTopic(e.target.value)}
                      />
                    </div>
                    <div className="form-group" style={{ marginBottom: 0 }}>
                      <label>🔗 Or YouTube Link (Auto-Extract Voice)</label>
                      <input
                        type="text"
                        placeholder="https://youtu.be/... (optional)"
                        value={songUrl}
                        onChange={(e) => setSongUrl(e.target.value)}
                      />
                    </div>
                  </div>
                  <div className="form-group" style={{ marginBottom: 0 }}>
                    <label>✍️ Full Script (Optional if YouTube Link or Voiceover uploaded)</label>
                    <textarea
                      rows="4"
                      placeholder="Apni kahani ya explainer script yahan likhein — Gemini iske hisab se 3D characters & scenes banayega..."
                      value={fullScript}
                      onChange={(e) => setFullScript(e.target.value)}
                    />
                  </div>
                  <div className="form-group" style={{ marginBottom: 0 }}>
                    <label>🎙️ Or Upload Voiceover Audio (.mp3 / .wav / .m4a)</label>
                    <input type="file" accept=".mp3,.wav,.m4a,.aac,.ogg" onChange={handleAudioFileUpload} />
                    {isAudioUploading && <small style={{ color: '#fbbf24' }}>Uploading voiceover...</small>}
                    {uploadedAudioPath && !isAudioUploading && <small style={{ color: '#4ade80' }}>✅ Voiceover ready: {uploadedAudioFile?.name}</small>}
                  </div>
                </div>
              )}

              <div className="responsive-grid-2" style={{ marginTop: '14px' }}>
                <div className="form-group" style={{ marginBottom: 0 }}>
                  <label>📐 Aspect Ratio</label>
                  <select value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value)}>
                    <option value="16:9">16:9 Landscape (YouTube)</option>
                    <option value="9:16">9:16 Vertical (Shorts / Reels)</option>
                  </select>
                </div>
                <div className="form-group" style={{ marginBottom: 0 }}>
                  <label>⏱️ Duration Mode</label>
                  <div style={{
                    padding: '10px 12px', borderRadius: '10px',
                    background: 'rgba(251, 191, 36, 0.10)', border: '1px solid rgba(251, 191, 36, 0.35)',
                    color: '#fde68a', fontSize: '0.82rem', fontWeight: 600
                  }}>
                    🤖 Auto-Decided from Full Script / Song Length
                  </div>
                </div>
              </div>
            </div>
          ) : (
            /* Regular Dashboard (Shown for all other 30+ categories) */
            <>
              <div id="tour-topic-script">
                <div className="responsive-grid-2">
                  <div className="form-group">
                    <label>Main Topic</label>
                    <input 
                      type="text" 
                      value={topic} 
                      onChange={e => setTopic(e.target.value)} 
                      placeholder="e.g. History of AI, Space Exploration"
                    />
                  </div>

                  <div className="form-group">
                    <label>Category / Niche (30+ High-Impact Visual Categories)</label>
                    <CustomSelect 
                      theme={theme}
                      value={category} 
                      onChange={(val) => {
                        setCategory(val);
                        if (val.includes('Color Anime')) {
                          setAfterEffectsSubstyle('color_anime');
                        } else if (val.includes('Documentary')) {
                          setAfterEffectsSubstyle('documentary');
                        }
                      }}
                      options={ULTRA_CATEGORIES.map(cat => ({
                        value: cat,
                        label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Hash size={16} /> {cat.substring(cat.indexOf(' ') + 1)}</span>
                      }))}
                    />
                  </div>
                </div>

                {category === '✍️ Custom Category (Type Below)' && (
                  <div className="form-group">
                    <label>Custom Category / Niche Name</label>
                    <input 
                      type="text" 
                      value={customCategory} 
                      onChange={e => setCustomCategory(e.target.value)} 
                      placeholder="Type your custom niche (e.g. Cyberpunk Anime, Ancient Rome)"
                    />
                  </div>
                )}

                <div className="form-group">
                  <button 
                    className="button" 
                    onClick={handleAutoGenerate}
                    disabled={isGeneratingScript}
                    style={{ 
                      width: '100%', 
                      marginBottom: '1.5rem', 
                      background: isLimitExhausted ? 'linear-gradient(135deg, #ef4444 0%, #f97316 100%)' : 'linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%)', 
                      color: 'white',
                      border: 'none',
                      borderRadius: '14px',
                      padding: '13px 20px',
                      fontWeight: '800',
                      fontSize: '0.98rem',
                      boxShadow: isLimitExhausted ? '0 6px 22px rgba(239, 68, 68, 0.5)' : '0 6px 22px rgba(59, 130, 246, 0.45)', 
                      cursor: 'pointer'
                    }}
                  >
                    {isGeneratingScript 
                      ? 'Generating Script via Cloxel AI Engine...' 
                      : (isLimitExhausted ? '🔒 Free 2 Limit Exhausted (Click to Upgrade)' : '✨ Auto-Generate Script via AI')}
                  </button>
                </div>
              </div>

              <div id="tour-scenes-editor">
                {(videoType === 'long' || videoType === 'ultra') ? (
                  <div className="form-group">
                    <label>{videoType === 'ultra' ? '⚡ Ultra Mode Script (Multi-Character / Cinematic Script)' : 'Full Video Script (AI generated or custom)'}</label>
                    <textarea 
                      rows={8}
                      value={fullScript}
                      onChange={e => setFullScript(e.target.value)}
                      placeholder={videoType === 'ultra' ? 'Paste or write your Ultra Cinematic Multi-Character script here...' : 'Paste or write your full video script here. Our smart AI will automatically split it into matching scenes and generate appropriate background visuals.'}
                    />
                  </div>
                ) : (
                  <div className="scenes-list">
                    {scenes.map((scene, index) => (
                      <div key={index} className="scene-card" style={{ borderLeft: '4px solid var(--primary)', paddingLeft: '1rem', marginBottom: '1.5rem' }}>
                        <h4 style={{ color: '#a855f7', marginBottom: '0.5rem' }}>Scene {index + 1} ({index * 10}s - {(index + 1) * 10}s)</h4>
                        <div className="form-group">
                          <label>Script Chunk</label>
                          <textarea 
                            rows={2}
                            value={scene.text}
                            onChange={e => handleSceneChange(index, 'text', e.target.value)}
                            placeholder="Enter script text for this part..."
                          />
                        </div>
                        <div className="form-group">
                          <label>Video Search Keyword</label>
                          <input 
                            type="text" 
                            value={scene.keyword}
                            onChange={e => handleSceneChange(index, 'keyword', e.target.value)}
                            placeholder="e.g. galaxy stars"
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}

        </main>

        <aside className="panel" id="tour-video-settings">
          <h2 style={{ display: 'flex', alignItems: 'center', gap: '8px' }}><Settings size={26} /> Video Settings</h2>

          {videoType === 'ultra' ? (
            <>
              <div className="form-group" style={{ marginBottom: '1.2rem' }}>
                <label style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontWeight: '800' }}>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}><Sparkles size={16} color="#a855f7" /> Engine Generation Mode</span>
                  <span style={{ fontSize: '0.74rem', padding: '2px 8px', borderRadius: '6px', fontWeight: 'bold', background: generationMode === 'documentary' ? 'rgba(234, 179, 8, 0.2)' : (generationMode === 'ultra' ? 'rgba(168, 85, 247, 0.2)' : 'rgba(6, 182, 212, 0.2)'), color: generationMode === 'documentary' ? '#facc15' : (generationMode === 'ultra' ? '#c084fc' : '#38bdf8') }}>
                    {generationMode === 'documentary' ? '🎬 3D Documentary Motion' : (generationMode === 'ultra' ? '✨ Ultra Photo Motion' : '🎥 Standard Stock Video')}
                  </span>
                </label>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '8px', marginTop: '6px' }}>
                  <button
                    type="button"
                    onClick={() => {
                      setGenerationMode('documentary');
                      setAfterEffectsSubstyle('documentary');
                    }}
                    style={{
                      padding: '10px 10px',
                      borderRadius: '14px',
                      border: generationMode === 'documentary' 
                        ? '2px solid #eab308' 
                        : (theme === 'pastel' ? '2px solid #8b5cf6' : '1px solid rgba(255,255,255,0.12)'),
                      background: generationMode === 'documentary' 
                        ? 'linear-gradient(135deg, #eab308 0%, #ca8a04 100%)' 
                        : (theme === 'pastel' ? 'rgba(255, 255, 255, 0.94)' : 'rgba(15, 23, 42, 0.6)'),
                      color: generationMode === 'documentary' 
                        ? '#ffffff' 
                        : (theme === 'pastel' ? '#581c87' : '#94a3b8'),
                      fontSize: '0.80rem',
                      fontWeight: '800',
                      cursor: 'pointer',
                      textAlign: 'center',
                      boxShadow: generationMode === 'documentary' ? '0 4px 15px rgba(234, 179, 8, 0.4)' : 'none',
                      transition: 'all 0.2s ease'
                    }}
                  >
                    <span style={{ display: 'flex', alignItems: 'center', gap: '5px', justifyContent: 'center' }}><Sparkles size={15} /> 3D Documentary</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => setGenerationMode('ultra')}
                    style={{
                      padding: '10px 10px',
                      borderRadius: '14px',
                      border: generationMode === 'ultra' 
                        ? '2px solid #a855f7' 
                        : (theme === 'pastel' ? '2px solid #8b5cf6' : '1px solid rgba(255,255,255,0.12)'),
                      background: generationMode === 'ultra' 
                        ? 'linear-gradient(135deg, #a855f7 0%, #7e22ce 100%)' 
                        : (theme === 'pastel' ? 'rgba(255, 255, 255, 0.94)' : 'rgba(15, 23, 42, 0.6)'),
                      color: generationMode === 'ultra' 
                        ? '#ffffff' 
                        : (theme === 'pastel' ? '#581c87' : '#94a3b8'),
                      fontSize: '0.80rem',
                      fontWeight: '800',
                      cursor: 'pointer',
                      textAlign: 'center',
                      boxShadow: generationMode === 'ultra' ? '0 4px 15px rgba(168, 85, 247, 0.4)' : 'none',
                      transition: 'all 0.2s ease'
                    }}
                  >
                    <span style={{ display: 'flex', alignItems: 'center', gap: '5px', justifyContent: 'center' }}><Layers size={15} /> Ultra Photo Motion</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => setGenerationMode('standard')}
                    style={{
                      padding: '10px 10px',
                      borderRadius: '14px',
                      border: generationMode === 'standard' 
                        ? '2px solid #06b6d4' 
                        : (theme === 'pastel' ? '2px solid #8b5cf6' : '1px solid rgba(255,255,255,0.12)'),
                      background: generationMode === 'standard' 
                        ? 'linear-gradient(135deg, #06b6d4 0%, #0891b2 100%)' 
                        : (theme === 'pastel' ? 'rgba(255, 255, 255, 0.94)' : 'rgba(15, 23, 42, 0.6)'),
                      color: generationMode === 'standard' 
                        ? '#ffffff' 
                        : (theme === 'pastel' ? '#581c87' : '#94a3b8'),
                      fontSize: '0.80rem',
                      fontWeight: '800',
                      cursor: 'pointer',
                      textAlign: 'center',
                      boxShadow: generationMode === 'standard' ? '0 4px 15px rgba(6, 182, 212, 0.4)' : 'none',
                      transition: 'all 0.2s ease'
                    }}
                  >
                    <span style={{ display: 'flex', alignItems: 'center', gap: '5px', justifyContent: 'center' }}><Clapperboard size={15} /> Standard Stock Video</span>
                  </button>
                </div>
              </div>

              <div className="form-group" style={{ marginBottom: '1.2rem' }}>
                <label style={{ fontWeight: '800', display: 'flex', alignItems: 'center', gap: '6px' }}><Layout size={16} /> Aspect Ratio / Video Size</label>
                <CustomSelect 
                  theme={theme}
                  value={aspectRatio} 
                  onChange={(val) => setAspectRatio(val)}
                  options={[
                    { value: '16:9', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Tv size={16} /> 16:9 Landscape HD (1920×1080)</span> },
                    { value: '9:16', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Smartphone size={16} /> 9:16 Vertical HD (1080×1920)</span> },
                    { value: '1:1', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Square size={16} /> 1:1 Square HD (1080×1080)</span> }
                  ]}
                />
              </div>

              <div className="form-group" style={{ marginBottom: '1.2rem' }}>
                <label style={{ fontWeight: '800', display: 'flex', alignItems: 'center', gap: '6px' }}><Palette size={16} /> Cinematic Filter & Style</label>
                <CustomSelect 
                  theme={theme}
                  value={filterStyle} 
                  onChange={(val) => setFilterStyle(val)}
                  options={[
                    { value: 'warm_epic', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sun size={16} /> Warm Epic (Maharana Pratap / Historic / Warrior)</span> },
                    { value: 'vintage_parchment', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Scroll size={16} /> Vintage Parchment (Sepia Canvas)</span> },
                    { value: 'dramatic_cinematic', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Clapperboard size={16} /> Dramatic Cinematic (Teal-Orange Movie Grade)</span> },
                    { value: 'none', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Circle size={16} /> Standard / Original Colors</span> }
                  ]}
                />
              </div>
            </>
          ) : (
            <div className="form-group" style={{ marginBottom: '1.2rem' }}>
              <label style={{ fontWeight: '800', display: 'flex', alignItems: 'center', gap: '6px' }}><Layout size={16} /> Video Aspect Ratio</label>
              <div style={{
                padding: '10px 14px',
                borderRadius: '12px',
                background: theme === 'pastel' ? 'rgba(139, 92, 246, 0.08)' : 'rgba(255, 255, 255, 0.05)',
                border: theme === 'pastel' ? '1px solid rgba(139, 92, 246, 0.25)' : '1px solid rgba(255, 255, 255, 0.12)',
                color: theme === 'pastel' ? '#581c87' : '#cbd5e1',
                fontSize: '0.85rem',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '700' }}>
                  {videoType === 'short' ? (
                    <><Smartphone size={16} color="#a855f7" /> 9:16 Vertical HD (Auto-Locked for Shorts)</>
                  ) : (
                    <><Tv size={16} color="#06b6d4" /> 16:9 Landscape HD (Auto-Locked for Long)</>
                  )}
                </span>
                <span style={{ fontSize: '0.72rem', background: 'rgba(168, 85, 247, 0.18)', color: '#c084fc', padding: '2px 8px', borderRadius: '6px', fontWeight: 'bold' }}>
                  LOCKED
                </span>
              </div>
            </div>
          )}
          
          <div className="form-group">
            <label>AI Voice</label>
            <CustomSelect 
              theme={theme}
              value={voiceId} 
              onChange={(val) => setVoiceId(val)}
              options={[
                { value: 'hi-IN-MadhurNeural', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><User size={16} /> Male (Hindi)</span> },
                { value: 'hi-IN-SwaraNeural', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><User size={16} /> Female (Hindi)</span> },
                { value: 'kokoro-hf_alpha', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#f43f5e" /> Kokoro Hindi Female (Alpha HQ)</span> },
                { value: 'kokoro-hm_omega', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#0284c7" /> Kokoro Hindi Male (Omega HQ)</span> },
                { value: 'en-US-GuyNeural', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><User size={16} /> Male (English)</span> },
                { value: 'en-US-JennyNeural', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><User size={16} /> Female (English)</span> },
                { value: 'kokoro-af_heart', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#ec4899" /> Kokoro English Female (Heart HQ)</span> },
                { value: 'kokoro-af_bella', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#f472b6" /> Kokoro English Female (Bella Ultra HQ)</span> },
                { value: 'kokoro-am_adam', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#3b82f6" /> Kokoro English Male (Adam HQ)</span> },
                { value: 'kokoro-am_michael', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#60a5fa" /> Kokoro English Male (Michael Natural)</span> },
                { value: 'kokoro-bf_emma', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#a855f7" /> Kokoro British Female (Emma HQ)</span> },
                { value: 'kokoro-bm_george', label: <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Sparkles size={16} color="#10b981" /> Kokoro British Male (George HQ)</span> }
              ]}
            />
          </div>

          <div className="form-group">
            <label style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.6rem' }}>
              <span>Font Family (Visual Preview)</span>
              <span style={{ fontSize: '0.72rem', padding: '2px 8px', borderRadius: '6px', background: 'rgba(168, 85, 247, 0.2)', color: '#c084fc', fontWeight: 'bold' }}>
                {scriptLanguage === 'hindi' ? '🇮🇳 Hindi Fonts Active' : (scriptLanguage === 'hinglish' ? '⚡ Hinglish Fonts Active' : '🌐 English Fonts Active')}
              </span>
            </label>
            <CustomSelect 
              theme={theme}
              value={fontName} 
              onChange={(val) => setFontName(val)}
              options={filteredFontList.map(f => {
                const fontClean = f.replace(/\.[^/.]+$/, "");
                const isHindi = f.toLowerCase().startsWith("ams ") || f.toLowerCase().includes("devanagari") || f.toLowerCase().includes("yatra") || f.toLowerCase().includes("rozha") || f.toLowerCase().includes("kalam") || f.toLowerCase().includes("mukta") || f.toLowerCase().includes("modak") || f.toLowerCase().includes("ranga") || f.toLowerCase().includes("tiro");
                let tag = "";
                if (scriptLanguage === 'hindi' || isHindi) tag = " (Hindi)";
                else if (scriptLanguage === 'hinglish') tag = " (Hinglish)";
                return {
                  value: f,
                  label: `${fontClean}${tag}`,
                  fontFamily: `'${fontClean}', Montserrat, Poppins, Arial, sans-serif`
                };
              })}
            />
          </div>
          
          <div className="form-group">
            <label style={{ display: 'flex', alignItems: 'center', gap: '6px' }}><Music size={16} /> Background Music Track</label>
            <CustomSelect 
              theme={theme}
              value={bgMusic} 
              onChange={(val) => setBgMusic(val)}
              options={bgMusicList.map(m => ({ 
                value: m, 
                label: m === 'random' ? <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Dices size={16} /> Random Background Music</span> : (m === 'none' ? <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Ban size={16} /> No Background Music</span> : <span style={{display: 'flex', alignItems: 'center', gap: '6px'}}><Music size={16} /> {m}</span>)
              }))}
            />
          </div>

          <div className="form-group">
            <label>Font Size</label>
            <input 
              type="number" 
              value={fontSize} 
              onChange={e => setFontSize(e.target.value)} 
            />
          </div>

          <div className="form-group">
            <label style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span>Subtitle Highlight Color</span>
              <span style={{ 
                fontSize: '0.75rem', 
                padding: '2px 10px', 
                borderRadius: '8px', 
                background: fontColor, 
                color: ['#FFFFFF', 'yellow', 'cyan', '#00FF00', '#FFD700', '#34D399'].includes(fontColor) ? '#000000' : '#FFFFFF',
                fontWeight: '800',
                boxShadow: `0 0 12px ${fontColor}`
              }}>
                PREVIEW
              </span>
            </label>
            <div style={{ 
              display: 'grid', 
              gridTemplateColumns: 'repeat(auto-fit, minmax(40px, 1fr))', 
              gap: '8px', 
              background: 'rgba(15, 23, 42, 0.6)', 
              padding: '12px', 
              borderRadius: '16px', 
              border: '1px solid rgba(168, 85, 247, 0.35)',
              marginTop: '6px'
            }}>
              {[
                { value: 'yellow', hex: '#FFFF00', name: 'Yellow' },
                { value: '#00FF00', hex: '#00FF00', name: 'Neon Green' },
                { value: '#FF00FF', hex: '#FF00FF', name: 'Magenta' },
                { value: 'cyan', hex: '#00FFFF', name: 'Cyan' },
                { value: '#FF3333', hex: '#FF3333', name: 'Flame Red' },
                { value: '#FF9900', hex: '#FF9900', name: 'Electric Orange' },
                { value: '#A855F7', hex: '#A855F7', name: 'Violet' },
                { value: '#00BFFF', hex: '#00BFFF', name: 'Sky Blue' },
                { value: '#FFFFFF', hex: '#FFFFFF', name: 'White' },
                { value: '#FFD700', hex: '#FFD700', name: 'Gold' },
                { value: '#34D399', hex: '#34D399', name: 'Mint' },
                { value: '#EC4899', hex: '#EC4899', name: 'Hot Pink' }
              ].map((item) => {
                const isSelected = fontColor === item.value;
                return (
                  <button
                    key={item.value}
                    type="button"
                    onClick={() => setFontColor(item.value)}
                    title={item.name}
                    style={{
                      height: '34px',
                      borderRadius: '10px',
                      background: item.hex,
                      border: isSelected ? '3px solid #ffffff' : '1px solid rgba(255, 255, 255, 0.15)',
                      boxShadow: isSelected ? `0 0 16px ${item.hex}, inset 0 0 4px rgba(0,0,0,0.5)` : '0 2px 6px rgba(0,0,0,0.4)',
                      cursor: 'pointer',
                      transform: isSelected ? 'scale(1.12)' : 'scale(1)',
                      transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}
                  >
                    {isSelected && (
                      <span style={{ 
                        color: ['#FFFFFF', 'yellow', 'cyan', '#00FF00', '#FFD700', '#34D399'].includes(item.value) ? '#000000' : '#FFFFFF', 
                        fontWeight: '900', 
                        fontSize: '0.85rem' 
                      }}>
                        ✓
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          <button 
            type="button" 
            id="tour-generate-btn"
            className="btn-primary button" 
            onClick={handleGenerateVideo}
            disabled={isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing'}
            style={{ 
              width: '100%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginTop: '2rem',
              background: (isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing')
                ? 'linear-gradient(135deg, #4b5563 0%, #374151 100%)'
                : (isLimitExhausted ? 'linear-gradient(135deg, #f59e0b 0%, #ef4444 100%)' : 'linear-gradient(135deg, #a855f7 0%, #c084fc 50%, #06b6d4 100%)'),
              color: '#ffffff',
              border: 'none',
              borderRadius: '16px',
              padding: '14px 24px',
              fontSize: '1.05rem',
              fontWeight: '900',
              boxShadow: (isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing') ? 'none' : (isLimitExhausted ? '0 8px 30px rgba(239, 68, 68, 0.6)' : '0 8px 30px rgba(168, 85, 247, 0.55)'),
              textShadow: '0 2px 4px rgba(0,0,0,0.3)',
              cursor: (isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing') ? 'not-allowed' : 'pointer',
              opacity: (isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing') ? 0.75 : 1
            }}
          >
            {(isGeneratingVideo || jobStatus === 'processing' || jobStatus === 'initializing')
              ? '⏳ Starting Video Generation (Locked 🔒)...' 
              : (isLimitExhausted ? '🔒 Free 2 Video Limit Reached - Unlock Premium' : (isSongVideoMode ? '🚀 Generate Ultra Song Video' : '🚀 Generate Video'))}
          </button>

          {isGeneratingVideo && (
            <div style={{ marginTop: '12px', textAlign: 'center' }}>
              <button
                type="button"
                onClick={handleCancelGeneration}
                style={{
                  background: 'rgba(239, 68, 68, 0.14)',
                  color: '#f87171',
                  border: '1px solid rgba(239, 68, 68, 0.4)',
                  padding: '9px 24px',
                  borderRadius: '12px',
                  fontSize: '0.9rem',
                  fontWeight: '700',
                  cursor: 'pointer',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: '0 4px 15px rgba(239, 68, 68, 0.15)'
                }}
              >
                <Ban size={16} /> 🛑 Cancel Video Generation
              </button>
            </div>
          )}

          {renderErrorNotice}

          {jobStatus && (
            <div style={{ marginTop: '1.5rem', textAlign: 'center', background: 'rgba(255, 255, 255, 0.04)', padding: '20px', borderRadius: '16px', border: '1px solid rgba(168, 85, 247, 0.3)', boxShadow: '0 10px 30px rgba(0,0,0,0.5)' }}>
              <div className={`status-badge status-${jobStatus}`} style={{ display: 'inline-block', padding: '6px 14px', borderRadius: '20px', fontSize: '0.85rem', fontWeight: 'bold', textTransform: 'uppercase', marginBottom: '12px' }}>
                Status: {jobStatus.toUpperCase()}
              </div>

              {jobStatus === 'client_rendering' && clientRenderPayload && (
                <ClientWebGLRenderer
                  payload={clientRenderPayload}
                  apiBase={API_BASE}
                  userId={userId}
                  onComplete={({ blobUrl, cloudinaryUrl: cldUrl }) => {
                    if (cldUrl) setCloudinaryUrl(cldUrl);
                    setDownloadUrl(blobUrl || `${API_BASE}/download/${clientRenderPayload.job_id}`);
                    setJobStatus('completed');
                    setIsGeneratingVideo(false);
                    if (userId) {
                      try { localStorage.removeItem(`cloxel_active_job_${userId}`); } catch (e) {}
                      fetchHistory();
                      fetchSubscriptionStatus();
                    }
                  }}
                  onError={(errMsg) => {
                    setJobStatus(null);
                    setIsGeneratingVideo(false);
                    setRenderError({
                      title: '⚠️ Browser GPU Render Error',
                      reason: errMsg,
                      action: 'Ensure WebGL is enabled in your browser and try again.',
                    });
                  }}
                />
              )}

              {jobStatus === 'processing' && (
                <div style={{ marginTop: '0.5rem' }}>
                  <lottie-player 
                    src="/loding.json" 
                    background="transparent" 
                    speed="1" 
                    style={{ width: '180px', height: '180px', margin: '0 auto', display: 'block' }} 
                    loop 
                    autoplay
                  ></lottie-player>
                  <h4 style={{ color: '#ffffff', fontSize: '1.15rem', marginTop: '10px', marginBottom: '8px', fontWeight: '800' }}>
                    🎬 Rendering Your AI Video... ({jobProgress}%)
                  </h4>
                  <div style={{ maxWidth: '420px', margin: '0 auto 10px auto', height: '10px', background: 'rgba(15, 23, 42, 0.85)', borderRadius: '999px', overflow: 'hidden', border: '1px solid rgba(168, 85, 247, 0.35)' }}>
                    <div style={{
                      width: `${Math.max(4, jobProgress)}%`,
                      height: '100%',
                      background: 'linear-gradient(90deg, #a855f7, #f59e0b)',
                      transition: 'width 0.4s ease'
                    }} />
                  </div>
                  <p style={{ color: '#c084fc', fontSize: '0.88rem', fontWeight: 'bold', marginBottom: '6px' }}>
                    {jobStageMsg || 'Combining Voice, Visual Clips, Subtitles & Background Music'}
                  </p>
                  <p style={{ color: '#94a3b8', fontSize: '0.8rem', margin: 0 }}>
                    💡 You can keep using the dashboard! Edit scripts, change settings, or view history while rendering proceeds.
                  </p>

                  {/* Dedicated In-Card Cancel Button */}
                  <div style={{ marginTop: '18px' }}>
                    <button
                      type="button"
                      onClick={handleCancelGeneration}
                      style={{
                        background: 'rgba(239, 68, 68, 0.15)',
                        color: '#f87171',
                        border: '1px solid rgba(239, 68, 68, 0.45)',
                        padding: '10px 22px',
                        borderRadius: '12px',
                        fontSize: '0.9rem',
                        fontWeight: '700',
                        cursor: 'pointer',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '8px',
                        transition: 'all 0.2s ease',
                        boxShadow: '0 4px 15px rgba(239, 68, 68, 0.2)'
                      }}
                      onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(239, 68, 68, 0.3)'; }}
                      onMouseLeave={(e) => { e.currentTarget.style.background = 'rgba(239, 68, 68, 0.15)'; }}
                    >
                      <Ban size={16} /> 🛑 Cancel Video Generation
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {cloudinaryUrl ? (
            <div className="video-result">
              <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid rgba(16, 185, 129, 0.4)', padding: '8px 12px', borderRadius: '10px', fontSize: '0.8rem', color: '#6ee7b7', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span>🔊 Audio Master Synced: Click play to listen with full sound!</span>
              </div>
              <video src={cloudinaryUrl} controls autoPlay loop></video>
              <a href={cloudinaryUrl} target="_blank" rel="noreferrer" className="download-link">
                Open in Cloudinary
              </a>
            </div>
          ) : downloadUrl ? (
            <div className="video-result">
              <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid rgba(16, 185, 129, 0.4)', padding: '8px 12px', borderRadius: '10px', fontSize: '0.8rem', color: '#6ee7b7', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span>🔊 Audio Master Synced: Click play to listen with full sound!</span>
              </div>
              <video src={downloadUrl} controls autoPlay loop></video>
              <a href={downloadUrl} target="_blank" rel="noreferrer" className="download-link">
                Download Direct Video
              </a>
            </div>
          ) : null}
        </aside>
      </div>

      {isSidebarOpen && (
        <div className="sidebar-backdrop" onClick={() => setIsSidebarOpen(false)}>
          <div className="sidebar-drawer" onClick={e => e.stopPropagation()}>
            <div className="sidebar-header">
              <h3>Menu & Profile</h3>
              <button className="sidebar-close-btn" onClick={() => setIsSidebarOpen(false)}>×</button>
            </div>

            <div className="sidebar-profile" style={{ display: 'flex', flexDirection: 'column', gap: '10px', background: 'rgba(255,255,255,0.04)', padding: '14px', borderRadius: '16px', border: '1px solid rgba(168,85,247,0.3)', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div style={{ position: 'relative', cursor: 'pointer', flexShrink: 0 }} title="Click to change profile picture">
                  {subStatus?.profile_pic ? (
                    <img src={subStatus.profile_pic} alt="Profile" style={{ width: '50px', height: '50px', borderRadius: '50%', objectFit: 'cover', border: '2px solid #a855f7' }} />
                  ) : (
                    <div className="profile-avatar" style={{ width: '50px', height: '50px', fontSize: '1.4rem', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #3b0764 0%, #6b21a8 100%)', borderRadius: '50%', color: '#c084fc', border: '2px solid #a855f7' }}>
                      {subStatus?.name ? subStatus.name.charAt(0).toUpperCase() : '👤'}
                    </div>
                  )}
                  <label htmlFor="profile-pic-input" style={{ position: 'absolute', bottom: '-2px', right: '-2px', background: '#a855f7', color: 'white', borderRadius: '50%', width: '22px', height: '22px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.7rem', cursor: 'pointer' }}>
                    📷
                  </label>
                  <input id="profile-pic-input" type="file" accept="image/*" onChange={handleProfilePicUpload} style={{ display: 'none' }} />
                </div>

                <div style={{ textAlign: 'left', flex: 1, overflow: 'hidden' }}>
                  <h4 className="sidebar-profile-name" style={{ margin: '0 0 2px 0', fontSize: '1.05rem', fontWeight: '800', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {subStatus?.name || 'Account Active'}
                  </h4>
                  <div style={{ fontSize: '0.78rem', color: subStatus?.has_active_subscription ? '#34d399' : '#c084fc', fontWeight: 'bold' }}>
                    👑 {subStatus?.has_active_subscription ? `${(subStatus.plan_type || 'combo').toUpperCase()} PLAN (ACTIVE)` : (subStatus?.has_active_ultra_subscription ? 'ULTRA CINEMATIC (ACTIVE)' : `Free Demo (${subStatus?.free_demo_count ?? 2}/2)`)}
                  </div>
                  <div style={{ fontSize: '0.72rem', color: isAutoScheduleActive ? '#34d399' : '#94a3b8', fontWeight: 'bold', marginTop: '2px' }}>
                    {isAutoScheduleActive ? '🟢 Auto-Publishing: ACTIVE' : '🔴 Auto-Publishing: PAUSED'}
                  </div>
                </div>
              </div>

              {(subStatus.email || subStatus.phone || subStatus.country) && (
                <div style={{ borderTop: '1px solid rgba(255,255,255,0.08)', paddingTop: '8px', display: 'flex', flexDirection: 'column', gap: '4px', fontSize: '0.75rem', color: '#cbd5e1', textAlign: 'left' }}>
                  {subStatus.email && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      <span>📧</span> <span>{subStatus.email}</span>
                    </div>
                  )}
                  {subStatus.phone && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <span>📞</span> <span>{subStatus.phone}</span>
                    </div>
                  )}
                  {subStatus.country && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <span>📍</span> <span>{subStatus.country}</span>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div style={{ marginBottom: '12px' }}>
              <YouTubeIntegration 
                userId={userId} 
                hasActiveSubscription={subStatus.has_active_subscription} 
                onUpgradeClick={() => openPricingModal()} 
                onStatusChange={(statusData) => {
                  setYtStatus(statusData);
                  if (statusData && (statusData.linked === false || statusData.unlinked_reset)) {
                    setAutoSchedule({ schedule_enabled: false });
                    setEnableCheckbox(false);
                    fetchAutoSchedule();
                  }
                }}
                triggerAlert={triggerAlert}
                compact={true}
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginBottom: '14px' }}>
              <button 
                className="btn-upgrade-sidebar" 
                style={{ 
                  background: isAutoScheduleActive ? 'linear-gradient(135deg, #059669 0%, #10b981 100%)' : 'linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%)', 
                  boxShadow: isAutoScheduleActive ? '0 4px 15px rgba(16, 185, 129, 0.4)' : '0 4px 15px rgba(6, 182, 212, 0.3)', 
                  padding: '8px 10px', 
                  fontSize: '0.8rem', 
                  whiteSpace: 'nowrap',
                  border: isAutoScheduleActive ? '1px solid #34d399' : 'none'
                }}
                onClick={() => { setIsSidebarOpen(false); setShowAutoUploadModal(true); }}
              >
                {isAutoScheduleActive ? '⚡ Auto-Schedule (🟢 ACTIVE)' : '⚙️ Auto-Schedule'}
              </button>

              <button 
                className="btn-upgrade-sidebar" 
                style={{ padding: '8px 10px', fontSize: '0.8rem', whiteSpace: 'nowrap' }} 
                onClick={() => openPricingModal()}
              >
                👑 Upgrade
              </button>
            </div>

            <div className="sidebar-history-section">
              <h4>🕒 Your Video History ({history.length})</h4>
              {history.length === 0 ? (
                <p className="no-history-msg">No videos generated yet.</p>
              ) : (
                <div className="sidebar-history-list">
                  {history.map((vid, idx) => (
                    <div key={idx} className="sidebar-history-card">
                      <p className="history-card-topic">{vid.topic || 'Untitled Video'}</p>
                      <p className="history-card-date">
                        {vid.created_at ? new Date(vid.created_at).toLocaleString() : ''}
                      </p>
                      <div style={{ display: 'flex', gap: '8px', marginTop: '6px' }}>
                        <button 
                          className="history-watch-btn" 
                          style={{ flex: 1, padding: '6px 12px', fontSize: '0.8rem', border: 'none', borderRadius: '8px', cursor: 'pointer', background: 'linear-gradient(135deg, #a855f7 0%, #ec4899 100%)', color: 'white', fontWeight: 'bold' }}
                          onClick={() => setPlayingHistoryVideo({
                            topic: vid.topic || 'Untitled Video',
                            videoUrl: vid.cloudinary_url || `${API_BASE}/download/${vid.job_id}`,
                            downloadUrl: vid.cloudinary_url || `${API_BASE}/download/${vid.job_id}`
                          })}
                        >
                          ▶ Play Video In-App
                        </button>
                      </div>
                      {!vid.cloudinary_url && (
                        <span className="history-local-tag">Local file</span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="sidebar-footer">
              <button className="btn-logout-sidebar" onClick={() => { setIsSidebarOpen(false); handleLogout(); }}>
                🚪 Logout
              </button>
            </div>
          </div>
        </div>
      )}

      {showPricingModal && (
        <div className="pricing-modal-overlay" style={{ zIndex: 5000 }} onClick={() => setShowPricingModal(false)}>
          <div className="pricing-modal-card" onClick={e => e.stopPropagation()}>
            <button className="modal-close-btn" onClick={() => setShowPricingModal(false)}>×</button>
            
            <div className="pricing-header">
              <span className="pricing-badge">👑 MEMBERSHIP PLANS</span>
              <h2>Choose Your Monthly Video Plan</h2>
              <p>Unlock 30 days of daily automated AI video creation and auto-uploads.</p>
            </div>

            <div className="pricing-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))' }}>
              <div 
                className={`pricing-card ${selectedPlan === 'ultra' ? 'featured' : ''}`}
                onClick={() => setSelectedPlan('ultra')}
                style={{ 
                  cursor: 'pointer', 
                  border: selectedPlan === 'ultra' ? '2px solid #ec4899' : (subStatus.has_active_ultra_subscription ? '2px solid #22c55e' : '1px solid rgba(255, 255, 255, 0.12)'),
                  boxShadow: selectedPlan === 'ultra' ? '0 0 25px rgba(236, 72, 153, 0.4)' : 'none',
                  opacity: (isPaymentProcessing && selectedPlan !== 'ultra') ? 0.6 : 1
                }}
              >
                {subStatus.has_active_ultra_subscription ? (
                  <div className="card-tag" style={{ background: '#22c55e', color: '#ffffff', fontWeight: 'bold' }}>✅ ACTIVE ULTRA PLAN</div>
                ) : (
                  <div className="card-tag" style={{ background: selectedPlan === 'ultra' ? 'linear-gradient(135deg, #ec4899 0%, #a855f7 100%)' : 'rgba(255,255,255,0.1)' }}>SPECIAL ULTRA</div>
                )}
                <h3>Ultra Cinematic</h3>
                <div className="plan-price">₹20 <span>/ month</span></div>
                <p className="plan-desc">Multi-Character & Documentary Auto-Uploads.</p>
                <ul className="plan-features">
                  <li>✅ Daily 1 Ultra Mode Video for 30 Days</li>
                  <li>✅ YouTube Auto-Upload Enabled</li>
                  <li>✅ Multi-Character Dialogue & Ink FX</li>
                  <li style={{ opacity: 0.6 }}>❌ Standard Short Video (9:16) Not Included</li>
                  <li style={{ opacity: 0.6 }}>❌ Standard Long Video (16:9) Not Included</li>
                </ul>
                <button 
                  className={`btn-buy-plan ${selectedPlan === 'ultra' ? 'featured-btn' : ''}`} 
                  disabled={isPaymentProcessing}
                  style={{ 
                    background: subStatus.has_active_ultra_subscription ? '#16a34a' : (selectedPlan === 'ultra' ? 'linear-gradient(135deg, #ec4899 0%, #a855f7 100%)' : 'rgba(255, 255, 255, 0.08)'),
                    color: (selectedPlan === 'ultra' || subStatus.has_active_ultra_subscription) ? '#ffffff' : '#94a3b8',
                    cursor: isPaymentProcessing ? 'not-allowed' : 'pointer'
                  }}
                  onClick={(e) => { e.stopPropagation(); setSelectedPlan('ultra'); handleBuyPlan('ultra'); }}
                >
                  {isPaymentProcessing && selectedPlan === 'ultra' ? '⏳ Connecting...' : (subStatus.has_active_ultra_subscription ? '✅ Ultra Active (1 Month Limit)' : 'Subscribe for ₹20')}
                </button>
              </div>

              <div 
                className={`pricing-card ${selectedPlan === 'short' ? 'featured' : ''}`}
                onClick={() => setSelectedPlan('short')}
                style={{ 
                  cursor: 'pointer',
                  border: selectedPlan === 'short' ? '2px solid #a855f7' : (subStatus.plan_type === 'short' ? '2px solid #22c55e' : '1px solid rgba(255, 255, 255, 0.12)'),
                  boxShadow: selectedPlan === 'short' ? '0 0 25px rgba(168, 85, 247, 0.4)' : 'none',
                  opacity: (isPaymentProcessing && selectedPlan !== 'short') ? 0.6 : 1
                }}
              >
                {subStatus.plan_type === 'short' ? (
                  <div className="card-tag" style={{ background: '#22c55e', color: '#ffffff' }}>✅ ACTIVE PLAN</div>
                ) : (
                  <div className="card-tag">30 DAYS</div>
                )}
                <h3>Short Starter</h3>
                <div className="plan-price">₹50 <span>/ month</span></div>
                <p className="plan-desc">Perfect for Shorts & Reels creators.</p>
                <ul className="plan-features">
                  <li>✅ Daily 1 Short Video (9:16) for 30 Days</li>
                  <li>✅ YouTube Auto-Upload Enabled</li>
                  <li>✅ Cloud Storage & History</li>
                  <li style={{ opacity: 0.6 }}>❌ Standard Long Video (16:9) Not Included</li>
                  <li style={{ opacity: 0.6 }}>❌ Ultra Cinematic Mode Not Included</li>
                </ul>
                <button 
                  className={`btn-buy-plan ${selectedPlan === 'short' ? 'featured-btn' : ''}`} 
                  disabled={isPaymentProcessing}
                  style={{ 
                    background: subStatus.plan_type === 'short' ? '#16a34a' : (selectedPlan === 'short' ? 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)' : 'rgba(255, 255, 255, 0.08)'),
                    color: (selectedPlan === 'short' || subStatus.plan_type === 'short') ? '#ffffff' : '#94a3b8',
                    cursor: isPaymentProcessing ? 'not-allowed' : 'pointer'
                  }}
                  onClick={(e) => { e.stopPropagation(); setSelectedPlan('short'); handleBuyPlan('short'); }}
                >
                  {isPaymentProcessing && selectedPlan === 'short' ? '⏳ Connecting...' : (subStatus.plan_type === 'short' ? '✅ Active (Stack +30 Days ₹50)' : 'Subscribe for ₹50')}
                </button>
              </div>

              <div 
                className={`pricing-card ${selectedPlan === 'long' ? 'featured' : ''}`}
                onClick={() => setSelectedPlan('long')}
                style={{ 
                  cursor: 'pointer',
                  border: selectedPlan === 'long' ? '2px solid #a855f7' : (subStatus.plan_type === 'long' ? '2px solid #22c55e' : '1px solid rgba(255, 255, 255, 0.12)'),
                  boxShadow: selectedPlan === 'long' ? '0 0 25px rgba(168, 85, 247, 0.4)' : 'none',
                  opacity: (isPaymentProcessing && selectedPlan !== 'long') ? 0.6 : 1
                }}
              >
                {subStatus.plan_type === 'long' ? (
                  <div className="card-tag" style={{ background: '#22c55e', color: '#ffffff' }}>✅ ACTIVE PLAN</div>
                ) : (
                  <div className="card-tag gold">POPULAR</div>
                )}
                <h3>Long Master</h3>
                <div className="plan-price">₹100 <span>/ month</span></div>
                <p className="plan-desc">For full-length YouTube video channels.</p>
                <ul className="plan-features">
                  <li>✅ Daily 1 Long Video (16:9) for 30 Days</li>
                  <li>✅ YouTube Auto-Upload Enabled</li>
                  <li>✅ Cloud Storage & History</li>
                  <li style={{ opacity: 0.6 }}>❌ Standard Short Video (9:16) Not Included</li>
                  <li style={{ opacity: 0.6 }}>❌ Ultra Cinematic Mode Not Included</li>
                </ul>
                <button 
                  className={`btn-buy-plan ${selectedPlan === 'long' ? 'featured-btn' : ''}`} 
                  disabled={isPaymentProcessing}
                  style={{ 
                    background: subStatus.plan_type === 'long' ? '#16a34a' : (selectedPlan === 'long' ? 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)' : 'rgba(255, 255, 255, 0.08)'),
                    color: (selectedPlan === 'long' || subStatus.plan_type === 'long') ? '#ffffff' : '#94a3b8',
                    cursor: isPaymentProcessing ? 'not-allowed' : 'pointer'
                  }}
                  onClick={(e) => { e.stopPropagation(); setSelectedPlan('long'); handleBuyPlan('long'); }}
                >
                  {isPaymentProcessing && selectedPlan === 'long' ? '⏳ Connecting...' : (subStatus.plan_type === 'long' ? '✅ Active (Stack +30 Days ₹100)' : 'Subscribe for ₹100')}
                </button>
              </div>

              <div 
                className={`pricing-card ${selectedPlan === 'combo' ? 'featured' : ''}`}
                onClick={() => setSelectedPlan('combo')}
                style={{ 
                  cursor: 'pointer',
                  border: selectedPlan === 'combo' ? '2px solid #a855f7' : (subStatus.plan_type === 'combo' ? '2px solid #22c55e' : '1px solid rgba(255, 255, 255, 0.12)'),
                  boxShadow: selectedPlan === 'combo' ? '0 0 25px rgba(168, 85, 247, 0.4)' : 'none',
                  opacity: (isPaymentProcessing && selectedPlan !== 'combo') ? 0.6 : 1
                }}
              >
                {subStatus.plan_type === 'combo' ? (
                  <div className="card-tag" style={{ background: '#22c55e', color: '#ffffff' }}>✅ ACTIVE PLAN</div>
                ) : (
                  <div className="card-tag purple">BEST VALUE</div>
                )}
                <h3>Pro Combo</h3>
                <div className="plan-price">₹119 <span>/ month</span></div>
                <p className="plan-desc">All-in-one power suite for max reach.</p>
                <ul className="plan-features">
                  <li>✅ Daily 1 Short + 1 Long Video for 30 Days</li>
                  <li>✅ YouTube Auto-Upload Enabled</li>
                  <li>✅ Priority AI Rendering</li>
                  <li style={{ opacity: 0.6 }}>❌ Ultra Cinematic Mode Not Included</li>
                </ul>
                <button 
                  className={`btn-buy-plan ${selectedPlan === 'combo' ? 'featured-btn' : ''}`} 
                  disabled={isPaymentProcessing}
                  style={{ 
                    background: subStatus.plan_type === 'combo' ? '#16a34a' : (selectedPlan === 'combo' ? 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)' : 'rgba(255, 255, 255, 0.08)'),
                    color: (selectedPlan === 'combo' || subStatus.plan_type === 'combo') ? '#ffffff' : '#94a3b8',
                    cursor: isPaymentProcessing ? 'not-allowed' : 'pointer'
                  }}
                  onClick={(e) => { e.stopPropagation(); setSelectedPlan('combo'); handleBuyPlan('combo'); }}
                >
                  {isPaymentProcessing && selectedPlan === 'combo' ? '⏳ Connecting...' : (subStatus.plan_type === 'combo' ? '✅ Active (Stack +30 Days ₹119)' : 'Subscribe for ₹119')}
                </button>
              </div>
            </div>

            <div className="pricing-footer">
              🔒 Safe & Secure Payments via Razorpay.
            </div>
          </div>
        </div>
      )}

      {showPaymentSuccessModal && (
        <div className="pricing-modal-overlay" onClick={() => setShowPaymentSuccessModal(false)}>
          <div className="pricing-modal-card" style={{ maxWidth: '420px', textAlign: 'center', padding: '40px 24px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }} onClick={e => e.stopPropagation()}>
            <lottie-player 
              src="/payment.json" 
              background="transparent" 
              speed="1" 
              style={{ width: '220px', height: '220px', margin: '0 auto' }} 
              autoplay
            ></lottie-player>

            <h2 style={{ color: '#22c55e', fontSize: '1.8rem', marginTop: '16px', marginBottom: '8px', textAlign: 'center', display: 'block', width: '100%' }}>
              🎉 Payment Successful!
            </h2>
            <p style={{ color: '#cbd5e1', fontSize: '0.95rem', marginBottom: '24px', textAlign: 'center', display: 'block', width: '100%' }}>
              Your 30-Day Membership has been activated. You can now generate videos and auto-upload to YouTube!
            </p>

            <button 
              className="btn-hero-cta" 
              style={{ width: '100%', padding: '14px', fontSize: '1rem' }} 
              onClick={() => setShowPaymentSuccessModal(false)}
            >
              Start Creating Videos →
            </button>
          </div>
        </div>
      )}
      {(isGeneratingScript || isPaymentProcessing) && (
        <div className="pricing-modal-overlay" style={{ zIndex: 4000, background: 'rgba(10, 7, 24, 0.85)', backdropFilter: 'blur(10px)' }}>
          <div style={{ maxWidth: '480px', textAlign: 'center', padding: '20px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
            <lottie-player 
              src="/loding.json" 
              background="transparent" 
              speed="1" 
              style={{ width: '260px', height: '260px', margin: '0 auto', display: 'block' }} 
              loop 
              autoplay
            ></lottie-player>
            <h3 style={{ color: '#ffffff', fontSize: '1.5rem', marginTop: '14px', marginBottom: '8px', fontWeight: '800', textAlign: 'center', display: 'block', width: '100%' }}>
              {isGeneratingScript ? 'Generating AI Video Script...' : 'Preparing Checkout...'}
            </h3>
            <p style={{ color: '#c084fc', fontSize: '0.95rem', fontWeight: 'bold', marginBottom: '6px', textAlign: 'center', display: 'block', width: '100%' }}>
              Processing request via Cloxel AI Cloud
            </p>
            <p style={{ color: '#cbd5e1', fontSize: '0.85rem', margin: 0, textAlign: 'center', display: 'block', width: '100%' }}>
              Please wait a moment while we process your request.
            </p>
          </div>
        </div>
      )}
      {playingHistoryVideo && (
        <div className="pricing-modal-overlay" onClick={() => setPlayingHistoryVideo(null)} style={{ zIndex: 3000 }}>
          <div className="pricing-modal-card" style={{ maxWidth: '640px', padding: '32px 24px', textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }} onClick={e => e.stopPropagation()}>
            <button className="modal-close-btn" onClick={() => setPlayingHistoryVideo(null)}>×</button>
            
            <h3 style={{ color: '#ffffff', fontSize: '1.3rem', marginBottom: '16px', fontWeight: '800', textAlign: 'center', display: 'block', width: '100%' }}>
              🎬 {playingHistoryVideo.topic}
            </h3>

            <div style={{ borderRadius: '16px', overflow: 'hidden', background: '#000', marginBottom: '20px', border: '1px solid rgba(168,85,247,0.4)', boxShadow: '0 10px 30px rgba(0,0,0,0.8)' }}>
              <video 
                src={playingHistoryVideo.videoUrl} 
                controls 
                autoPlay 
                style={{ width: '100%', maxHeight: '65vh', display: 'block' }}
              ></video>
            </div>

            <div style={{ display: 'flex', gap: '12px', justifyContent: 'center' }}>
              <a 
                href={playingHistoryVideo.downloadUrl} 
                target="_blank" 
                rel="noreferrer" 
                className="btn-hero-cta" 
                style={{ padding: '10px 20px', fontSize: '0.9rem', textDecoration: 'none' }}
              >
                ⬇ Download Video
              </a>
              <button 
                className="button secondary" 
                style={{ width: 'auto', padding: '10px 20px' }} 
                onClick={() => setPlayingHistoryVideo(null)}
              >
                Close Player
              </button>
            </div>
          </div>
        </div>
      )}
      {showAutoUploadModal && (
        <div className="pricing-modal-overlay" onClick={() => {
          setShowAutoUploadModal(false);
          if (activeTourType === 'schedule') {
            setActiveTourType(null);
            setSpotlightRect(null);
          }
        }} style={{ zIndex: 3000 }}>
          <div className="pricing-modal-card" style={{ maxWidth: '680px', padding: '36px' }} onClick={e => e.stopPropagation()}>
            <button className="sidebar-close-btn" style={{ position: 'absolute', top: '20px', right: '20px', background: 'none', border: 'none', color: '#fff', fontSize: '1.8rem', cursor: 'pointer' }} onClick={() => {
              setShowAutoUploadModal(false);
              if (activeTourType === 'schedule') {
                setActiveTourType(null);
                setSpotlightRect(null);
              }
            }}>×</button>

            <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', width: '100%', marginBottom: '24px' }}>
              <span className="pricing-badge" style={{ background: 'rgba(6, 182, 212, 0.2)', color: '#38bdf8' }}>🤖 AUTOMATED YOUTUBE ENGINE</span>
              <h2 style={{ color: '#ffffff', fontSize: '1.8rem', marginTop: '8px', fontWeight: '800', textAlign: 'center', display: 'block', width: '100%', margin: '8px auto 0 auto' }}>
                Auto-Upload & Schedule Mode
              </h2>
              <p style={{ color: '#94a3b8', fontSize: '0.85rem', textAlign: 'center', display: 'block', width: '100%', margin: '4px auto 0 auto' }}>
                Configure daily automatic video generation and YouTube channel publishing.
              </p>
              <div style={{ display: 'flex', justifyContent: 'center', marginTop: '12px' }}>
                <button 
                  type="button"
                  className="btn-tour-pill"
                  onClick={() => {
                    setActiveTourType('schedule');
                    setScheduleTourStep(0);
                  }}
                  title="Interactive Schedule Walkthrough"
                >
                  <span className="btn-tour-pill-beacon" />
                  <span className="btn-tour-pill-icon">
                    <Compass size={15} strokeWidth={2.4} />
                  </span>
                  <span>Schedule Guide</span>
                </button>
              </div>
            </div>

            <div id="tour-sched-status" style={{ background: 'rgba(255,255,255,0.04)', padding: '18px 20px', borderRadius: '16px', border: '1px solid rgba(6, 182, 212, 0.3)', marginBottom: '20px' }}>
              <h4 style={{ color: '#38bdf8', marginBottom: '10px', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                👑 Active Membership Plan Status
              </h4>
              <div className="responsive-grid-2" style={{ gap: '12px', fontSize: '0.85rem', color: '#cbd5e1' }}>
                <div><strong>Current Plan:</strong> <span style={{ color: '#c084fc', textTransform: 'uppercase', fontWeight: 'bold' }}>{subStatus.has_active_subscription ? `${subStatus.plan_type} (${autoSchedule.purchase_count || 1}x Stacked)` : 'Free Demo'}</span></div>
                <div><strong>Daily Video Limit:</strong> <span style={{ color: '#22c55e', fontWeight: 'bold' }}>{subStatus.daily_limit_text || (subStatus.plan_type === 'combo' ? '2 Videos Daily (1 Short + 1 Long)' : '1 Video Daily')}</span></div>
                <div><strong>Today Auto Short Reels:</strong> <span style={{ color: '#38bdf8' }}>{subStatus.today_auto_short_count ?? 0} / {subStatus.plan_type === 'combo' || subStatus.plan_type === 'short' ? '1' : '0'} Auto-Uploaded</span></div>
                <div><strong>Today Auto Long Videos:</strong> <span style={{ color: '#38bdf8' }}>{subStatus.today_auto_long_count ?? 0} / {subStatus.plan_type === 'combo' || subStatus.plan_type === 'long' ? '1' : '0'} Auto-Uploaded</span></div>
                <div><strong>Today Auto Ultra Videos:</strong> <span style={{ color: '#f472b6' }}>{subStatus.today_auto_ultra_count ?? 0} / {(subStatus.has_active_ultra_subscription || subStatus.plan_type === 'ultra' || autoSchedule.ultra_enabled) ? '1' : '0'} Auto-Uploaded</span></div>
                <div><strong>Auto-Publish Target:</strong> <span style={{ color: '#ffffff' }}>YouTube Automation Engine</span></div>
                <div><strong>Total History Count:</strong> <span style={{ color: '#c084fc' }}>{history.length} Videos Saved</span></div>
              </div>
            </div>

            <div style={{ background: 'rgba(0,0,0,0.35)', padding: '24px', borderRadius: '16px', border: '1px solid rgba(6, 182, 212, 0.3)', textAlign: 'left', marginBottom: '24px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '16px' }}>
                <span style={{ fontSize: '1.8rem' }}>🔐</span>
                <div>
                  <h3 style={{ color: '#ffffff', fontSize: '1.15rem', fontWeight: '800', margin: 0 }}>
                    Secret Auto-Generate Page Configuration
                  </h3>
                  <p style={{ color: '#94a3b8', fontSize: '0.8rem', margin: 0 }}>
                    Set exact video generation times & topics. All data syncs directly to your secure account.
                  </p>
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: isAutoScheduleActive ? 'rgba(34, 197, 94, 0.12)' : 'rgba(239, 68, 68, 0.12)', border: isAutoScheduleActive ? '1px solid rgba(52, 211, 153, 0.35)' : '1px solid rgba(239, 68, 68, 0.35)', borderRadius: '12px', padding: '10px 16px', marginBottom: '18px' }}>
                <span style={{ fontSize: '0.88rem', fontWeight: 'bold', color: '#ffffff' }}>Account Auto-Upload Status:</span>
                <span style={{ padding: '4px 14px', borderRadius: '20px', fontSize: '0.8rem', fontWeight: '800', background: isAutoScheduleActive ? 'linear-gradient(135deg, #059669 0%, #10b981 100%)' : 'rgba(239, 68, 68, 0.25)', color: '#ffffff', boxShadow: isAutoScheduleActive ? '0 0 12px rgba(52, 211, 153, 0.4)' : 'none' }}>
                  {isAutoScheduleActive ? '🟢 ENGINE ACTIVE & SAVED IN DB' : '🔴 ENGINE PAUSED'}
                </span>
              </div>

              <div style={{ background: 'rgba(6, 182, 212, 0.1)', border: '1px solid rgba(6, 182, 212, 0.3)', borderRadius: '12px', padding: '12px 16px', marginBottom: '18px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.85rem' }}>
                <div><span style={{ color: '#94a3b8' }}>Elapsed Membership Days:</span> <strong style={{ color: '#ffffff' }}>{autoSchedule.total_videos_created} Days Passed</strong></div>
                <div><span style={{ color: '#94a3b8' }}>Total Stacked Plan Remaining:</span> <strong style={{ color: '#38bdf8' }}>{autoSchedule.remaining_plan_videos} / {autoSchedule.total_plan_allowance || (subStatus.plan_type === 'combo' ? 60 : 30)} Videos Left</strong></div>
              </div>

              <div id="tour-sched-engines" style={{ background: 'rgba(15, 23, 42, 0.6)', border: '1px solid rgba(148, 163, 184, 0.2)', borderRadius: '14px', padding: '16px', marginBottom: '20px' }}>
                <h4 style={{ color: '#f8fafc', fontSize: '0.92rem', fontWeight: '800', margin: '0 0 12px 0', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  ⚡ Live Automation Engines Status Breakdown
                </h4>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '10px' }}>
                  <div style={{ background: (isAutoScheduleActive && (subStatus.plan_type === 'short' || subStatus.plan_type === 'combo')) ? 'rgba(34, 197, 94, 0.1)' : 'rgba(239, 68, 68, 0.08)', border: (isAutoScheduleActive && (subStatus.plan_type === 'short' || subStatus.plan_type === 'combo')) ? '1px solid rgba(34, 197, 94, 0.3)' : '1px solid rgba(239, 68, 68, 0.2)', borderRadius: '10px', padding: '10px 12px' }}>
                    <div style={{ fontSize: '0.8rem', fontWeight: 'bold', color: '#cbd5e1', marginBottom: '4px' }}>📱 9:16 Short Reels Engine</div>
                    <div style={{ fontSize: '0.78rem', fontWeight: '800', color: (isAutoScheduleActive && (subStatus.plan_type === 'short' || subStatus.plan_type === 'combo')) ? '#4ade80' : '#f87171' }}>
                      {(isAutoScheduleActive && (subStatus.plan_type === 'short' || subStatus.plan_type === 'combo')) ? `🟢 RUNNING (Daily @ ${autoSchedule.short_time || '10:00 AM'})` : '🔴 INACTIVE'}
                    </div>
                  </div>

                  <div style={{ background: (isAutoScheduleActive && (subStatus.plan_type === 'long' || subStatus.plan_type === 'combo')) ? 'rgba(34, 197, 94, 0.1)' : 'rgba(239, 68, 68, 0.08)', border: (isAutoScheduleActive && (subStatus.plan_type === 'long' || subStatus.plan_type === 'combo')) ? '1px solid rgba(34, 197, 94, 0.3)' : '1px solid rgba(239, 68, 68, 0.2)', borderRadius: '10px', padding: '10px 12px' }}>
                    <div style={{ fontSize: '0.8rem', fontWeight: 'bold', color: '#cbd5e1', marginBottom: '4px' }}>📽️ 16:9 Long Video Engine</div>
                    <div style={{ fontSize: '0.78rem', fontWeight: '800', color: (isAutoScheduleActive && (subStatus.plan_type === 'long' || subStatus.plan_type === 'combo')) ? '#4ade80' : '#f87171' }}>
                      {(isAutoScheduleActive && (subStatus.plan_type === 'long' || subStatus.plan_type === 'combo')) ? `🟢 RUNNING (Daily @ ${autoSchedule.long_time || '06:00 PM'})` : '🔴 INACTIVE'}
                    </div>
                  </div>

                  <div style={{ background: (isAutoScheduleActive && autoSchedule.ultra_enabled) ? 'rgba(236, 72, 153, 0.15)' : 'rgba(239, 68, 68, 0.08)', border: (isAutoScheduleActive && autoSchedule.ultra_enabled) ? '1px solid rgba(236, 72, 153, 0.4)' : '1px solid rgba(239, 68, 68, 0.2)', borderRadius: '10px', padding: '10px 12px' }}>
                    <div style={{ fontSize: '0.8rem', fontWeight: 'bold', color: '#cbd5e1', marginBottom: '4px' }}>🎬 Ultra 3D Motion Engine</div>
                    <div style={{ fontSize: '0.78rem', fontWeight: '800', color: (isAutoScheduleActive && autoSchedule.ultra_enabled) ? '#f472b6' : '#f87171' }}>
                      {(isAutoScheduleActive && autoSchedule.ultra_enabled) ? `🟢 RUNNING (Daily @ ${autoSchedule.ultra_time || '09:00 PM'} - 1/Mo)` : (autoSchedule.ultra_enabled ? '🟡 ENABLED (Main Switch Off)' : '🔴 TOGGLED OFF')}
                    </div>
                  </div>
                </div>
              </div>

              <div id="tour-sched-toggle" style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px', background: 'rgba(255,255,255,0.03)', padding: '12px 16px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.08)' }}>
                <input 
                  type="checkbox" 
                  id="auto-schedule-enable"
                  checked={enableCheckbox}
                  onChange={(e) => setEnableCheckbox(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: '#06b6d4', cursor: 'pointer' }}
                />
                <label htmlFor="auto-schedule-enable" style={{ color: '#ffffff', fontWeight: 'bold', fontSize: '0.9rem', cursor: 'pointer' }}>
                  Enable Daily Automated AI Video Generation & YouTube Upload
                </label>
              </div>

              <div id="tour-sched-settings">
                {(subStatus.plan_type === 'short' || subStatus.plan_type === 'combo') && (
                <div style={{ background: 'rgba(168,85,247,0.08)', padding: '18px', borderRadius: '14px', border: '1px solid rgba(168,85,247,0.3)', marginBottom: '20px' }}>
                  <h4 style={{ color: '#c084fc', marginBottom: '14px', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    📱 9:16 Short Reels Automation Settings
                  </h4>

                  <div style={{ marginBottom: '14px' }}>
                    <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginBottom: '6px' }}>
                      <input 
                        type="checkbox" 
                        id="short-auto-topic"
                        checked={autoSchedule.short_auto_topic !== false}
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, short_auto_topic: e.target.checked })}
                        style={{ width: '16px', height: '16px', accentColor: '#a855f7' }}
                      />
                      <label htmlFor="short-auto-topic" style={{ color: '#ffffff', fontSize: '0.85rem', fontWeight: 'bold' }}>
                        🎲 Dynamic AI Auto-Topic (Everyday New Trending Topic)
                      </label>
                    </div>

                    {autoSchedule.short_auto_topic === false && (
                      <textarea 
                        rows="2"
                        value={autoSchedule.short_topic || ''}
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, short_topic: e.target.value })}
                        placeholder="Enter custom Short topics separated by comma (e.g. Space Facts, Fitness Hacks)"
                        style={{ width: '100%', padding: '10px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', borderRadius: '8px', color: '#ffffff', fontSize: '0.85rem' }}
                      />
                    )}
                  </div>

                  <div className="responsive-grid-2" style={{ gap: '12px', fontSize: '0.82rem' }}>
                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Category / Niche (30+ Options):</label>
                      <select value={autoSchedule.short_category || '🎲 Random / All Categories'} onChange={(e) => setAutoSchedule({ ...autoSchedule, short_category: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                        {CATEGORIES.map((cat, i) => (
                          <option key={i} value={cat}>{cat.substring(cat.indexOf(' ') + 1)}</option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Voice:</label>
                      <select value={autoSchedule.short_voice || 'hi-IN-MadhurNeural'} onChange={(e) => setAutoSchedule({ ...autoSchedule, short_voice: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                        <option value="hi-IN-MadhurNeural">Madhur (Male, Hindi)</option>
                        <option value="hi-IN-SwaraNeural">Swara (Female, Hindi)</option>
                        <option value="kokoro-hf_alpha">Kokoro Hindi Female (Alpha HQ)</option>
                        <option value="kokoro-hm_omega">Kokoro Hindi Male (Omega HQ)</option>
                        <option value="en-US-GuyNeural">Guy (Male, English)</option>
                        <option value="en-US-JennyNeural">Jenny (Female, English)</option>
                        <option value="kokoro-af_heart">Kokoro English Female (Heart HQ)</option>
                        <option value="kokoro-af_bella">Kokoro English Female (Bella Ultra HQ)</option>
                        <option value="kokoro-am_adam">Kokoro English Male (Adam HQ)</option>
                        <option value="kokoro-am_michael">Kokoro English Male (Michael Natural)</option>
                        <option value="kokoro-bf_emma">Kokoro British Female (Emma HQ)</option>
                        <option value="kokoro-bm_george">Kokoro British Male (George HQ)</option>
                      </select>
                    </div>

                    <div>
                      {(() => {
                        const isShortH = (autoSchedule.short_voice || '').startsWith('hi') || (autoSchedule.short_voice || '').includes('hf_') || (autoSchedule.short_voice || '').includes('hm_');
                        return (
                          <>
                            <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Font Family ({isShortH ? 'Hindi' : 'English'}):</label>
                            <select value={autoSchedule.short_font || (isShortH ? 'Ams Aaditya.ttf' : 'Arial.ttf')} onChange={(e) => setAutoSchedule({ ...autoSchedule, short_font: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                              {fontList.filter(f => {
                                const isH = f.toLowerCase().startsWith("ams ") || f.toLowerCase().includes("devanagari");
                                return isShortH ? isH : !isH;
                              }).map((f, i) => {
                                const isHindi = f.toLowerCase().startsWith("ams ") || f.toLowerCase().includes("devanagari") || f.toLowerCase().includes("yatra") || f.toLowerCase().includes("rozha") || f.toLowerCase().includes("kalam") || f.toLowerCase().includes("mukta") || f.toLowerCase().includes("modak") || f.toLowerCase().includes("ranga") || f.toLowerCase().includes("tiro");
                                const fontClean = f.replace(/\.[^/.]+$/, "");
                                return (
                                  <option key={i} value={f}>{isHindi ? `${fontClean} (Hindi)` : fontClean}</option>
                                );
                              })}
                            </select>
                          </>
                        );
                      })()}
                    </div>

                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Reel Duration (10s - 55s Max):</label>
                      <input 
                        type="number" 
                        min="10" 
                        max="55" 
                        value={autoSchedule.short_duration || 30} 
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, short_duration: Math.min(55, Math.max(10, Number(e.target.value))) })}
                        style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                      />
                    </div>

                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Daily Upload Time (24h):</label>
                      <input 
                        type="time" 
                        value={autoSchedule.short_time || '10:00'} 
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, short_time: e.target.value })}
                        style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                      />
                    </div>
                  </div>
                </div>
              )}

              {(subStatus.plan_type === 'long' || subStatus.plan_type === 'combo') && (
                <div style={{ background: 'rgba(6,182,212,0.08)', padding: '18px', borderRadius: '14px', border: '1px solid rgba(6,182,212,0.3)', marginBottom: '20px' }}>
                  <h4 style={{ color: '#38bdf8', marginBottom: '14px', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    🖥️ 16:9 Long Video Automation Settings
                  </h4>

                  <div style={{ marginBottom: '14px' }}>
                    <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginBottom: '6px' }}>
                      <input 
                        type="checkbox" 
                        id="long-auto-topic"
                        checked={autoSchedule.long_auto_topic !== false}
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, long_auto_topic: e.target.checked })}
                        style={{ width: '16px', height: '16px', accentColor: '#06b6d4' }}
                      />
                      <label htmlFor="long-auto-topic" style={{ color: '#ffffff', fontSize: '0.85rem', fontWeight: 'bold' }}>
                        🎲 Dynamic AI Auto-Topic (Everyday New Deep-Dive Topic)
                      </label>
                    </div>

                    {autoSchedule.long_auto_topic === false && (
                      <textarea 
                        rows="2"
                        value={autoSchedule.long_topic || ''}
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, long_topic: e.target.value })}
                        placeholder="Enter custom Long Video topics separated by comma (e.g. Ancient Mysteries, AI Revolution)"
                        style={{ width: '100%', padding: '10px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', borderRadius: '8px', color: '#ffffff', fontSize: '0.85rem' }}
                      />
                    )}
                  </div>

                  <div className="responsive-grid-2" style={{ gap: '12px', fontSize: '0.82rem' }}>
                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Category / Niche (30+ Options):</label>
                      <select value={autoSchedule.long_category || '🎲 Random / All Categories'} onChange={(e) => setAutoSchedule({ ...autoSchedule, long_category: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                        {CATEGORIES.map((cat, i) => (
                          <option key={i} value={cat}>{cat.substring(cat.indexOf(' ') + 1)}</option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Voice:</label>
                      <select value={autoSchedule.long_voice || 'hi-IN-MadhurNeural'} onChange={(e) => setAutoSchedule({ ...autoSchedule, long_voice: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                        <option value="hi-IN-MadhurNeural">Madhur (Male, Hindi)</option>
                        <option value="hi-IN-SwaraNeural">Swara (Female, Hindi)</option>
                        <option value="kokoro-hf_alpha">Kokoro Hindi Female (Alpha HQ)</option>
                        <option value="kokoro-hm_omega">Kokoro Hindi Male (Omega HQ)</option>
                        <option value="en-US-GuyNeural">Guy (Male, English)</option>
                        <option value="en-US-JennyNeural">Jenny (Female, English)</option>
                        <option value="kokoro-af_heart">Kokoro English Female (Heart HQ)</option>
                        <option value="kokoro-af_bella">Kokoro English Female (Bella Ultra HQ)</option>
                        <option value="kokoro-am_adam">Kokoro English Male (Adam HQ)</option>
                        <option value="kokoro-am_michael">Kokoro English Male (Michael Natural)</option>
                        <option value="kokoro-bf_emma">Kokoro British Female (Emma HQ)</option>
                        <option value="kokoro-bm_george">Kokoro British Male (George HQ)</option>
                      </select>
                    </div>

                    <div>
                      {(() => {
                        const isLongH = (autoSchedule.long_voice || '').startsWith('hi') || (autoSchedule.long_voice || '').includes('hf_') || (autoSchedule.long_voice || '').includes('hm_');
                        return (
                          <>
                            <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Font Family ({isLongH ? 'Hindi' : 'English'}):</label>
                            <select value={autoSchedule.long_font || (isLongH ? 'Ams Aaditya.ttf' : 'Arial.ttf')} onChange={(e) => setAutoSchedule({ ...autoSchedule, long_font: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                              {fontList.filter(f => {
                                const isH = f.toLowerCase().startsWith("ams ") || f.toLowerCase().includes("devanagari");
                                return isLongH ? isH : !isH;
                              }).map((f, i) => {
                                const isHindi = f.toLowerCase().startsWith("ams ") || f.toLowerCase().includes("devanagari") || f.toLowerCase().includes("yatra") || f.toLowerCase().includes("rozha") || f.toLowerCase().includes("kalam") || f.toLowerCase().includes("mukta") || f.toLowerCase().includes("modak") || f.toLowerCase().includes("ranga") || f.toLowerCase().includes("tiro");
                                const fontClean = f.replace(/\.[^/.]+$/, "");
                                return (
                                  <option key={i} value={f}>{isHindi ? `${fontClean} (Hindi)` : fontClean}</option>
                                );
                              })}
                            </select>
                          </>
                        );
                      })()}
                    </div>

                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Video Duration (20s - 300s / 5m Max):</label>
                      <input 
                        type="number" 
                        min="20" 
                        max="300" 
                        value={autoSchedule.long_duration || 60} 
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, long_duration: Math.min(300, Math.max(20, Number(e.target.value))) })}
                        style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                      />
                    </div>

                    <div>
                      <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Daily Upload Time (24h):</label>
                      <input 
                        type="time" 
                        value={autoSchedule.long_time || '18:00'} 
                        onChange={(e) => setAutoSchedule({ ...autoSchedule, long_time: e.target.value })}
                        style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                      />
                    </div>
                  </div>
                </div>
              )}

              {(subStatus.has_active_ultra_subscription || subStatus.plan_type === 'ultra' || subStatus.plan_type === 'combo' || autoSchedule.ultra_enabled) && (
                <div style={{ background: 'rgba(236,72,153,0.08)', padding: '18px', borderRadius: '14px', border: '1px solid rgba(236,72,153,0.3)', marginBottom: '20px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
                    <h4 style={{ color: '#f472b6', margin: 0, fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                      🎬 Ultra Cinematic 3D Photo Motion Auto-Upload Workflow
                    </h4>
                    <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer', background: 'rgba(236,72,153,0.2)', padding: '4px 10px', borderRadius: '20px', border: '1px solid #ec4899' }}>
                      <input 
                        type="checkbox" 
                        checked={autoSchedule.ultra_enabled || false}
                        onChange={(e) => {
                          const willEnable = e.target.checked;
                          if (willEnable && (!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default' || autoSchedule.ultra_category.trim() === '')) {
                            triggerAlert("Category Required", "Please select an Ultra Category / Niche from the dropdown below before enabling Ultra mode!", "⚠️", "warning");
                            return;
                          }
                          setAutoSchedule({ ...autoSchedule, ultra_enabled: willEnable });
                        }}
                        style={{ width: '16px', height: '16px', accentColor: '#ec4899' }}
                      />
                      <span style={{ color: '#fff', fontSize: '0.8rem', fontWeight: 'bold' }}>
                        {autoSchedule.ultra_enabled ? '🟢 ENABLED' : '🔴 DISABLED'}
                      </span>
                    </label>
                  </div>

                  {/* MASTER CATEGORY / NICHE SELECTOR AT THE TOP */}
                  <div style={{
                    marginBottom: '14px',
                    background: 'rgba(15, 23, 42, 0.75)',
                    padding: '12px 14px',
                    borderRadius: '12px',
                    border: (!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default') ? '1.5px dashed #f43f5e' : '1px solid rgba(236,72,153,0.45)'
                  }}>
                    <label style={{ display: 'block', fontSize: '0.84rem', fontWeight: 'bold', color: '#e2e8f0', marginBottom: '6px' }}>
                      📁 Ultra Category / Niche (Choose Category to Activate): *
                    </label>
                    <select
                      value={autoSchedule.ultra_category || 'default'}
                      onChange={(e) => {
                        const val = e.target.value;
                        setAutoSchedule({
                          ...autoSchedule,
                          ultra_category: val,
                          ultra_enabled: (val && val !== 'default') ? autoSchedule.ultra_enabled : false
                        });
                      }}
                      style={{
                        width: '100%',
                        padding: '10px 12px',
                        background: '#1e1738',
                        border: (!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default') ? '1.5px solid #f43f5e' : '1px solid rgba(236,72,153,0.5)',
                        color: (!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default') ? '#fca5a5' : '#fff',
                        borderRadius: '8px',
                        fontSize: '0.88rem',
                        fontWeight: '600'
                      }}
                    >
                      <option value="default">-- Choose Category / Niche (Required to Enable) --</option>
                      {ULTRA_CATEGORIES.map((cat, i) => (
                        <option key={i} value={cat}>{cat}</option>
                      ))}
                    </select>

                    {(!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default') && (
                      <p style={{ margin: '6px 0 0 0', fontSize: '0.74rem', color: '#f87171' }}>
                        ⚠️ Ultra mode ko activate karne ke liye upar dropdown se koi Category (e.g. 🎵 Song Video, ✨ After Effect, etc.) choose karein!
                      </p>
                    )}
                  </div>

                  {(!autoSchedule.ultra_category || autoSchedule.ultra_category === 'default') ? (
                    <div style={{
                      background: 'rgba(244, 63, 94, 0.08)',
                      border: '1px solid rgba(244, 63, 94, 0.3)',
                      borderRadius: '12px',
                      padding: '16px',
                      textAlign: 'center',
                      color: '#cbd5e1',
                      fontSize: '0.85rem'
                    }}>
                      <div style={{ fontSize: '1.4rem', marginBottom: '6px' }}>🎯</div>
                      <div style={{ fontWeight: 'bold', color: '#f43f5e', marginBottom: '4px' }}>Category Selection Mandatory</div>
                      <div>Ultra mode chalu karne ke liye upar diye gaye dropdown se koi bhi Category (jaise <b>🎵 Song Video</b> ya <b>✨ After Effect</b>) select karein. Select karte hi uska dedicated dashboard open ho jayega!</div>
                    </div>
                  ) : autoSchedule.ultra_enabled && (
                    <>
                      {(() => {
                        const isUltraCartoonMaint = ((autoSchedule.ultra_category || '').toLowerCase().includes('3d cartoon blender') || (autoSchedule.ultra_category || '').toLowerCase().includes('cartoon blender new'));
                        if (isUltraCartoonMaint) {
                          return (
                            <div style={{ background: 'rgba(245, 158, 11, 0.08)', border: '1.5px solid rgba(245, 158, 11, 0.4)', borderRadius: '14px', padding: '18px', textAlign: 'center', marginTop: '8px' }}>
                              <div style={{ fontSize: '1.6rem', marginBottom: '6px' }}>🛠️</div>
                              <div style={{ fontWeight: 'bold', color: '#fbbf24', marginBottom: '4px' }}>3D Cartoon Blender New — Under Maintenance</div>
                              <div style={{ fontSize: '0.8rem', color: '#cbd5e1' }}>Auto-scheduling for this mode is paused during maintenance upgrades. Please select another Ultra category above.</div>
                            </div>
                          );
                        }
                        const isUltraSongVideo = (autoSchedule.ultra_category === '🎵 Song Video' || (autoSchedule.ultra_category || '').toLowerCase().includes('song'));
                        if (isUltraSongVideo) {
                          const curMood = autoSchedule.ultra_song_mood || 'romantic';
                          const moodPresets = (PHONK_VISUALIZER_PRESETS || []).filter(p => p.category === curMood);

                          return (
                            <div style={{ background: 'linear-gradient(135deg, rgba(30, 27, 75, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%)', padding: '16px', borderRadius: '16px', border: '1px solid rgba(236,72,153,0.35)', marginTop: '8px' }}>
                              {/* Category Header */}
                              <div style={{ marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <Music size={22} color="#ec4899" />
                                <div>
                                  <h5 style={{ margin: 0, color: '#f472b6', fontSize: '0.98rem', fontWeight: 'bold' }}>
                                    🎵 Ultra Song Video Auto-Upload Engine
                                  </h5>
                                  <p style={{ margin: 0, fontSize: '0.75rem', color: '#cbd5e1' }}>
                                    Daily automated music video creation synced to beat with YouTube auto-publishing!
                                  </p>
                                </div>
                              </div>

                              {/* 1. Singer & Song Selection Mode */}
                              <div style={{ marginBottom: '14px', background: 'rgba(15, 23, 42, 0.6)', padding: '12px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.08)' }}>
                                <label style={{ display: 'block', fontSize: '0.84rem', fontWeight: 'bold', color: '#e2e8f0', marginBottom: '8px' }}>
                                  1. Singer & Track Selection Mode
                                </label>
                                
                                <div style={{ display: 'flex', gap: '8px', marginBottom: '10px' }}>
                                  <button
                                    type="button"
                                    onClick={() => setAutoSchedule({ ...autoSchedule, ultra_is_random_singer: true })}
                                    style={{
                                      flex: 1,
                                      padding: '8px 12px',
                                      borderRadius: '10px',
                                      border: autoSchedule.ultra_is_random_singer !== false ? '2px solid #ec4899' : '1px solid rgba(255,255,255,0.12)',
                                      background: autoSchedule.ultra_is_random_singer !== false ? 'rgba(236,72,153,0.25)' : 'rgba(15,23,42,0.6)',
                                      color: '#fff',
                                      fontWeight: 'bold',
                                      fontSize: '0.80rem',
                                      cursor: 'pointer'
                                    }}
                                  >
                                    🎲 Random Top Singers (Category-matched)
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => setAutoSchedule({ ...autoSchedule, ultra_is_random_singer: false })}
                                    style={{
                                      flex: 1,
                                      padding: '8px 12px',
                                      borderRadius: '10px',
                                      border: autoSchedule.ultra_is_random_singer === false ? '2px solid #ec4899' : '1px solid rgba(255,255,255,0.12)',
                                      background: autoSchedule.ultra_is_random_singer === false ? 'rgba(236,72,153,0.25)' : 'rgba(15,23,42,0.6)',
                                      color: '#fff',
                                      fontWeight: 'bold',
                                      fontSize: '0.80rem',
                                      cursor: 'pointer'
                                    }}
                                  >
                                    🎙️ Specific Singer Name
                                  </button>
                                </div>

                                {autoSchedule.ultra_is_random_singer !== false ? (
                                  <div style={{ fontSize: '0.75rem', color: '#38bdf8', display: 'flex', alignItems: 'center', gap: '6px' }}>
                                    <Sparkles size={14} color="#38bdf8" style={{ flexShrink: 0 }} />
                                    <span>Autopilot Mode: Har roz aapki chuni gayi category (Sad, Romantic, Bhakti, etc.) ke top trending hit gaane automatically fetch honge!</span>
                                  </div>
                                ) : (
                                  <div className="responsive-grid-2" style={{ gap: '10px' }}>
                                    <div>
                                      <label style={{ fontSize: '0.76rem', color: '#cbd5e1', display: 'block', marginBottom: '3px' }}>Singer / Artist Name *</label>
                                      <input
                                        type="text"
                                        value={autoSchedule.ultra_singer_name || ''}
                                        onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_singer_name: e.target.value })}
                                        placeholder="e.g. Arijit Singh, Atif Aslam, Vishal Mishra"
                                        style={{ width: '100%', padding: '8px 10px', borderRadius: '8px', background: '#1e1738', border: '1px solid rgba(236,72,153,0.4)', color: '#fff', fontSize: '0.82rem' }}
                                      />
                                    </div>
                                    <div>
                                      <label style={{ fontSize: '0.76rem', color: '#cbd5e1', display: 'block', marginBottom: '3px' }}>Specific Song Name (Optional - Blank for Random Hit)</label>
                                      <input
                                        type="text"
                                        value={autoSchedule.ultra_song_title || ''}
                                        onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_song_title: e.target.value })}
                                        placeholder="e.g. Kesariya, Deewaniyat"
                                        style={{ width: '100%', padding: '8px 10px', borderRadius: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', fontSize: '0.82rem' }}
                                      />
                                    </div>
                                  </div>
                                )}
                              </div>

                              {/* 2. Song Mood & Category */}
                              <div style={{ marginBottom: '14px', background: 'rgba(15, 23, 42, 0.6)', padding: '12px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.08)' }}>
                                <label style={{ display: 'block', fontSize: '0.84rem', fontWeight: 'bold', color: '#e2e8f0', marginBottom: '8px' }}>
                                  2. Song Mood & Category (HD Visuals & Filters Match)
                                </label>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(115px, 1fr))', gap: '8px' }}>
                                  {[
                                    { id: 'romantic', label: 'Romantic / Love', icon: '❤️' },
                                    { id: 'sad', label: 'Sad / Dard', icon: '💔' },
                                    { id: 'party', label: 'Party / EDM', icon: '⚡' },
                                    { id: 'lofi', label: 'Lo-Fi / Chill', icon: '🌙' },
                                    { id: 'acoustic', label: 'Acoustic / Indie', icon: '🎸' },
                                    { id: 'devotional', label: 'Devotional / Bhakti', icon: '🪔' },
                                    { id: 'phonk', label: 'Phonk / Drift', icon: '🔥' },
                                  ].map(m => (
                                    <button
                                      key={m.id}
                                      type="button"
                                      onClick={() => {
                                        const newMood = m.id;
                                        setAutoSchedule({
                                          ...autoSchedule,
                                          ultra_song_mood: newMood,
                                          ultra_song_visual_mode: (newMood === 'phonk' && !['beat', 'video_beat'].includes(autoSchedule.ultra_song_visual_mode)) ? 'beat' : (autoSchedule.ultra_song_visual_mode || 'motion')
                                        });
                                      }}
                                      style={{
                                        padding: '7px 9px',
                                        borderRadius: '8px',
                                        border: (autoSchedule.ultra_song_mood || 'romantic') === m.id ? '2px solid #ec4899' : '1px solid rgba(255,255,255,0.12)',
                                        background: (autoSchedule.ultra_song_mood || 'romantic') === m.id ? 'rgba(236,72,153,0.3)' : 'rgba(15,23,42,0.6)',
                                        color: '#fff',
                                        fontSize: '0.78rem',
                                        fontWeight: 'bold',
                                        cursor: 'pointer'
                                      }}
                                    >
                                      {m.icon} {m.label}
                                    </button>
                                  ))}
                                </div>
                              </div>

                              {/* 3. Visual Creation Mode */}
                              <div style={{ marginBottom: '14px', background: 'rgba(15, 23, 42, 0.6)', padding: '12px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.08)' }}>
                                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px', flexWrap: 'wrap', gap: '6px' }}>
                                  <label style={{ fontSize: '0.84rem', fontWeight: 'bold', color: '#e2e8f0', margin: 0 }}>
                                    3. Visual Creation Mode
                                  </label>
                                  {autoSchedule.ultra_song_mood === 'phonk' && (
                                    <span style={{ fontSize: '0.72rem', color: '#f43f5e', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '4px' }}>
                                      🔥 Phonk Beat & Bass Exclusive (Photo vs Video)
                                    </span>
                                  )}
                                </div>
                                <div style={{ display: 'grid', gridTemplateColumns: autoSchedule.ultra_song_mood === 'phonk' ? 'repeat(auto-fit, minmax(200px, 1fr))' : 'repeat(auto-fit, minmax(130px, 1fr))', gap: '8px' }}>
                                  {(autoSchedule.ultra_song_mood === 'phonk' ? [
                                    { id: 'beat', label: 'Simple Beat Visualizer', icon: '⚡', desc: 'Pinterest 4K JDM/Anime Photo + Center Logo + 808 Bass Shake' },
                                    { id: 'video_beat', label: 'Video Simple Visualization', icon: '🎥', desc: 'Pinterest 4K Cartoon Anime Video Loop + Center Logo + 808 Shake' },
                                  ] : [
                                    { id: 'clips', label: 'Stock Video Clips', icon: '🎬', desc: 'Pexels 4K/HD video clips' },
                                    { id: 'motion', label: 'Ultra 3D Photo Motion', icon: '✨', desc: 'HD photos with motion cuts' },
                                    { id: 'beat', label: 'Simple Beat Visualizer', icon: '⚡', desc: 'Photo BG + Center Logo FX' },
                                    { id: 'video_beat', label: 'Video Simple Visualization', icon: '🎥', desc: 'Cartoon Video BG + Logo FX' },
                                  ]).map(v => {
                                    const effectiveVis = (autoSchedule.ultra_song_mood === 'phonk' && !['beat', 'video_beat'].includes(autoSchedule.ultra_song_visual_mode)) ? 'beat' : (autoSchedule.ultra_song_visual_mode || 'motion');
                                    const isSel = effectiveVis === v.id;
                                    return (
                                      <button
                                        key={v.id}
                                        type="button"
                                        onClick={() => setAutoSchedule({ ...autoSchedule, ultra_song_visual_mode: v.id })}
                                        style={{
                                          padding: '8px 10px',
                                          borderRadius: '8px',
                                          border: isSel ? '2px solid #a855f7' : '1px solid rgba(255,255,255,0.12)',
                                          background: isSel ? 'rgba(168,85,247,0.3)' : 'rgba(15,23,42,0.6)',
                                          color: '#fff',
                                          textAlign: 'left',
                                          cursor: 'pointer'
                                        }}
                                      >
                                        <div style={{ fontWeight: 'bold', fontSize: '0.80rem' }}>{v.icon} {v.label}</div>
                                        <div style={{ fontSize: '0.68rem', color: '#cbd5e1' }}>{v.desc}</div>
                                      </button>
                                    );
                                  })}
                                </div>
                              </div>

                              {/* 4. Visualizer Style (When Beat Visualizer or Video Simple Visualization is chosen) */}
                              {(autoSchedule.ultra_song_visual_mode === 'beat' || autoSchedule.ultra_song_visual_mode === 'video_beat' || autoSchedule.ultra_song_mood === 'phonk') && (
                                <div style={{ marginBottom: '14px', background: 'rgba(168,85,247,0.1)', padding: '12px', borderRadius: '12px', border: '1px solid rgba(168,85,247,0.3)' }}>
                                  <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 'bold', color: '#c084fc', marginBottom: '6px' }}>
                                    Visualizer Preset / Core FX Style ({moodPresets.length || 102} Unique FX for {curMood.toUpperCase()}):
                                  </label>
                                  <select
                                    value={autoSchedule.ultra_phonk_visualizer_style || 'random'}
                                    onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_phonk_visualizer_style: e.target.value })}
                                    style={{ width: '100%', padding: '8px 10px', background: '#1e1738', border: '1px solid rgba(168,85,247,0.4)', color: '#fff', borderRadius: '8px', fontSize: '0.82rem' }}
                                  >
                                    <option value="random">🎲 Auto / Random (Auto-picks unique preset for {curMood} every day)</option>
                                    {moodPresets.map(p => (
                                      <option key={p.id} value={p.id}>{p.name} [{p.tag}]</option>
                                    ))}
                                  </select>
                                </div>
                              )}

                              {/* 5. Format, Duration, Color, Upload Time Grid */}
                              <div className="responsive-grid-2" style={{ gap: '10px', fontSize: '0.80rem' }}>
                                <div>
                                  <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '3px' }}>Video Size / Aspect Ratio:</label>
                                  <select 
                                    value={autoSchedule.ultra_aspect_ratio || '16:9'} 
                                    onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_aspect_ratio: e.target.value })} 
                                    style={{ width: '100%', padding: '7px 10px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                                  >
                                    <option value="16:9">📺 16:9 Landscape HD (1920×1080)</option>
                                    <option value="9:16">📱 9:16 Vertical Shorts (1080×1920)</option>
                                  </select>
                                </div>

                                <div>
                                  <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '3px' }}>Daily Upload Time (24h):</label>
                                  <input 
                                    type="time" 
                                    value={autoSchedule.ultra_time || '21:00'} 
                                    onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_time: e.target.value })}
                                    style={{ width: '100%', padding: '7px 10px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                                  />
                                </div>

                                <div>
                                  <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '3px' }}>Video Duration:</label>
                                  <select
                                    value={autoSchedule.ultra_duration !== undefined ? autoSchedule.ultra_duration : 60}
                                    onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_duration: Number(e.target.value) })}
                                    style={{ width: '100%', padding: '7px 10px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                                  >
                                    <option value={20}>20s (Status - ~5 Scenes)</option>
                                    <option value={30}>30s (Reel/Short - ~8 Scenes)</option>
                                    <option value={45}>45s (Extended - ~11 Scenes)</option>
                                    <option value={60}>60s (1 Min - ~15 Scenes)</option>
                                    <option value={90}>90s (Extended - ~22 Scenes)</option>
                                    <option value={0}>Full Song (Auto-Sync)</option>
                                  </select>
                                </div>

                                <div>
                                  <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '3px' }}>Subtitle Highlight Color:</label>
                                  <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', alignItems: 'center', marginTop: '4px' }}>
                                    {['yellow', '#22c55e', '#ec4899', '#06b6d4', '#ef4444', '#f97316', '#a855f7', '#3b82f6', '#ffffff'].map(c => (
                                      <button
                                        key={c}
                                        type="button"
                                        onClick={() => setAutoSchedule({ ...autoSchedule, ultra_color: c })}
                                        style={{
                                          width: '22px',
                                          height: '22px',
                                          borderRadius: '6px',
                                          background: c,
                                          border: (autoSchedule.ultra_color || 'yellow') === c ? '2px solid #fff' : '1px solid rgba(0,0,0,0.4)',
                                          cursor: 'pointer',
                                          boxShadow: (autoSchedule.ultra_color || 'yellow') === c ? '0 0 6px ' + c : 'none'
                                        }}
                                      />
                                    ))}
                                  </div>
                                </div>
                              </div>
                            </div>
                          );
                        }

                        // Standard non-song ultra options
                        return (
                          <>
                            <div style={{ marginBottom: '14px' }}>
                              <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginBottom: '6px' }}>
                                <input 
                                  type="checkbox" 
                                  id="ultra-auto-topic"
                                  checked={autoSchedule.ultra_auto_topic !== false}
                                  onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_auto_topic: e.target.checked })}
                                  style={{ width: '16px', height: '16px', accentColor: '#ec4899' }}
                                />
                                <label htmlFor="ultra-auto-topic" style={{ color: '#ffffff', fontSize: '0.85rem', fontWeight: 'bold' }}>
                                  🎲 Dynamic AI Auto-Topic (History, Ancient Warriors & Science Mysteries)
                                </label>
                              </div>

                              {autoSchedule.ultra_auto_topic === false && (
                                <textarea 
                                  rows="2"
                                  value={autoSchedule.ultra_topic || ''}
                                  onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_topic: e.target.value })}
                                  placeholder="Enter custom Ultra topics separated by comma (e.g. Maharana Pratap, Ancient Warriors)"
                                  style={{ width: '100%', padding: '10px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', borderRadius: '8px', color: '#ffffff', fontSize: '0.85rem' }}
                                />
                              )}
                            </div>

                            <div className="responsive-grid-2" style={{ gap: '12px', fontSize: '0.82rem' }}>
                              <div>
                                <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Video Size / Aspect Ratio:</label>
                                <select 
                                  value={autoSchedule.ultra_aspect_ratio || '16:9'} 
                                  onChange={(e) => {
                                    const newRatio = e.target.value;
                                    const maxDur = newRatio === '9:16' ? 60 : 300;
                                    const currentDur = autoSchedule.ultra_duration || 60;
                                    setAutoSchedule({ 
                                      ...autoSchedule, 
                                      ultra_aspect_ratio: newRatio,
                                      ultra_duration: Math.min(maxDur, Math.max(20, currentDur))
                                    });
                                  }} 
                                  style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                                >
                                  <option value="16:9">📺 16:9 Landscape HD (1920×1080)</option>
                                  <option value="9:16">📱 9:16 Vertical Shorts (1080×1920)</option>
                                </select>
                              </div>

                              <div>
                                <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Voice:</label>
                                <select value={autoSchedule.ultra_voice || 'hi-IN-MadhurNeural'} onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_voice: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                                  <option value="hi-IN-MadhurNeural">Madhur (Male, Hindi)</option>
                                  <option value="hi-IN-SwaraNeural">Swara (Female, Hindi)</option>
                                  <option value="kokoro-hf_alpha">Kokoro Hindi Female (Alpha HQ)</option>
                                  <option value="kokoro-hm_omega">Kokoro Hindi Male (Omega HQ)</option>
                                  <option value="en-US-GuyNeural">Guy (Male, English)</option>
                                  <option value="en-US-JennyNeural">Jenny (Female, English)</option>
                                  <option value="kokoro-af_heart">Kokoro English Female (Heart HQ)</option>
                                  <option value="kokoro-af_bella">Kokoro English Female (Bella Ultra HQ)</option>
                                  <option value="kokoro-am_adam">Kokoro English Male (Adam HQ)</option>
                                  <option value="kokoro-am_michael">Kokoro English Male (Michael Natural)</option>
                                  <option value="kokoro-bf_emma">Kokoro British Female (Emma HQ)</option>
                                  <option value="kokoro-bm_george">Kokoro British Male (George HQ)</option>
                                </select>
                              </div>

                              <div>
                                <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Daily Upload Time (24h):</label>
                                <input 
                                  type="time" 
                                  value={autoSchedule.ultra_time || '21:00'} 
                                  onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_time: e.target.value })}
                                  style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                                />
                              </div>

                              {(() => {
                                const isUltraShort = (autoSchedule.ultra_aspect_ratio === '9:16');
                                const maxUltraDur = isUltraShort ? 60 : 300;
                                const labelText = isUltraShort ? "Ultra Duration (20s - 60s Max for Vertical Shorts):" : "Ultra Duration (20s - 300s / 5m Max):";
                                return (
                                  <div>
                                    <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>{labelText}</label>
                                    <input 
                                      type="number" 
                                      min="20" 
                                      max={maxUltraDur} 
                                      value={autoSchedule.ultra_duration || (isUltraShort ? 60 : 60)} 
                                      onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_duration: Math.min(maxUltraDur, Math.max(20, Number(e.target.value))) })}
                                      style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}
                                    />
                                  </div>
                                );
                              })()}

                              {(() => {
                                const catLow = (autoSchedule.ultra_category || '').toLowerCase();
                                const isCartoon = ['cartoon', 'anime', 'animation', 'character', 'comic'].some(k => catLow.includes(k));
                                if (!isCartoon) {
                                  return (
                                    <>
                                      <div>
                                        {(() => {
                                          const isUltraH = (autoSchedule.ultra_voice || '').startsWith('hi') || (autoSchedule.ultra_voice || '').includes('hf_') || (autoSchedule.ultra_voice || '').includes('hm_');
                                          return (
                                            <>
                                              <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Font Family ({isUltraH ? 'Hindi' : 'English'}):</label>
                                              <select value={autoSchedule.ultra_font || (isUltraH ? 'Ams Aaditya.ttf' : 'Arial.ttf')} onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_font: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                                                {(fontList && fontList.length > 0 ? fontList : ['Arial.ttf']).filter(f => {
                                                  const isH = f.toLowerCase().startsWith("ams ") || f.toLowerCase().includes("devanagari");
                                                  return isUltraH ? isH : !isH;
                                                }).map((font, i) => {
                                                  const isHindi = font.toLowerCase().startsWith("ams ") || font.toLowerCase().includes("devanagari");
                                                  const fontClean = font.replace(/\.[^/.]+$/, "");
                                                  return (
                                                    <option key={i} value={font}>{isHindi ? `${fontClean} (Hindi)` : fontClean}</option>
                                                  );
                                                })}
                                              </select>
                                            </>
                                          );
                                        })()}
                                      </div>

                                      <div>
                                        <label style={{ color: '#cbd5e1', display: 'block', marginBottom: '4px' }}>Subtitle Highlight Color:</label>
                                        <select value={autoSchedule.ultra_color || 'yellow'} onChange={(e) => setAutoSchedule({ ...autoSchedule, ultra_color: e.target.value })} style={{ width: '100%', padding: '8px', background: '#1e1738', border: '1px solid rgba(255,255,255,0.15)', color: '#fff', borderRadius: '8px' }}>
                                          <option value="yellow">🟡 Vivid Yellow</option>
                                          <option value="#00FF00">🟢 Neon Green</option>
                                          <option value="cyan">🔵 Cyan / Sky Blue</option>
                                          <option value="#FFD700">🏆 Royal Gold</option>
                                          <option value="#FFFFFF">⚪ Pure White</option>
                                          <option value="#FF00FF">Magenta / Hot Pink</option>
                                          <option value="#FF3333">🔥 Flame Red</option>
                                        </select>
                                      </div>
                                    </>
                                  );
                                }
                                return null;
                              })()}
                            </div>
                          </>
                        );
                      })()}
                    </>
                  )}
                </div>
              )}

              </div>

              <div id="tour-sched-actions" style={{ width: '100%' }}>
                {subStatus.has_active_subscription ? (
                  isAutoScheduleActive ? (
                    <button 
                      className="btn-hero-cta" 
                      style={{ width: '100%', padding: '14px', fontSize: '1rem', background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)', boxShadow: '0 4px 20px rgba(239, 68, 68, 0.4)' }}
                      onClick={() => setShowStopScheduleWarningModal(true)}
                    >
                      🛑 Stop Auto-Publishing Engine →
                    </button>
                  ) : (
                    <button 
                      className="btn-hero-cta" 
                      disabled={isSavingSchedule}
                      style={{ width: '100%', padding: '14px', fontSize: '1rem', background: isSavingSchedule ? 'rgba(255,255,255,0.15)' : 'linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%)', boxShadow: isSavingSchedule ? 'none' : '0 4px 20px rgba(6, 182, 212, 0.4)', opacity: isSavingSchedule ? 0.6 : 1, cursor: isSavingSchedule ? 'not-allowed' : 'pointer' }}
                      onClick={() => handleSaveAutoSchedule(true)}
                    >
                      {isSavingSchedule ? '⏳ Saving Settings to DB...' : '⚡ Start Auto-Publishing Engine →'}
                    </button>
                  )
                ) : (
                  <button 
                    className="btn-hero-cta" 
                    style={{ width: '100%', padding: '14px', fontSize: '0.92rem', background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)', boxShadow: '0 4px 20px rgba(239, 68, 68, 0.4)', opacity: 0.95 }}
                    onClick={() => {
                      setShowAutoUploadModal(false);
                      if (activeTourType === 'schedule') {
                        setActiveTourType(null);
                        setSpotlightRect(null);
                      }
                      setShowPricingModal(true);
                    }}
                  >
                    🔒 Active Membership Required — Click to Upgrade Plan & Unlock Auto-Schedule 👑
                  </button>
                )}
              </div>
            </div>

            <div style={{ textAlign: 'center' }}>
              <button className="button secondary" style={{ width: 'auto', padding: '8px 24px' }} onClick={() => {
                setShowAutoUploadModal(false);
                if (activeTourType === 'schedule') {
                  setActiveTourType(null);
                  setSpotlightRect(null);
                }
              }}>
                Close Settings
              </button>
            </div>
          </div>
        </div>
      )}

      {showStopScheduleWarningModal && (
        <div className="pricing-modal-overlay" style={{ zIndex: 4000 }} onClick={() => setShowStopScheduleWarningModal(false)}>
          <div 
            style={{ 
              maxWidth: '460px', 
              width: '90%',
              padding: '32px 28px', 
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'rgba(255, 255, 255, 0.04)', 
              borderRadius: '24px', 
              border: '1px solid rgba(239, 68, 68, 0.45)', 
              boxShadow: '0 20px 50px rgba(239, 68, 68, 0.25)', 
              backdropFilter: 'blur(20px)',
              WebkitBackdropFilter: 'blur(20px)'
            }} 
            onClick={e => e.stopPropagation()}
          >
            <div style={{ fontSize: '3rem', marginBottom: '12px', textAlign: 'center' }}>⚠️</div>
            <h3 style={{ color: '#ef4444', fontSize: '1.4rem', fontWeight: '800', marginBottom: '12px', textAlign: 'center', display: 'block', width: '100%' }}>
              Stop Auto-Publishing Warning
            </h3>
            <p style={{ color: '#cbd5e1', fontSize: '0.92rem', lineHeight: '1.5', marginBottom: '24px', textAlign: 'center', display: 'block', width: '100%' }}>
              If you stop auto-publishing now, your automated daily video generation and YouTube channel publishing will be <strong>completely STOPPED</strong>.<br/><br/>
              When you re-enable it in the future, you will need to re-configure your daily upload schedule. Are you sure you want to stop?
            </p>
            <div style={{ display: 'flex', gap: '12px' }}>
              <button 
                className="button secondary" 
                style={{ flex: 1, padding: '12px' }}
                onClick={() => setShowStopScheduleWarningModal(false)}
              >
                Cancel / Keep Active
              </button>
              <button 
                className="button" 
                style={{ flex: 1, padding: '12px', background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)', color: '#fff', border: 'none', fontWeight: 'bold' }}
                onClick={() => handleSaveAutoSchedule(false)}
              >
                🛑 Yes, Stop Everything Now
              </button>
            </div>
          </div>
        </div>
      )}

      {customAlert && (
        <div 
          className="pricing-modal-overlay" 
          style={{ zIndex: 5000, background: 'rgba(10, 7, 24, 0.45)', backdropFilter: 'blur(16px)', WebkitBackdropFilter: 'blur(16px)' }}
          onClick={() => setCustomAlert(null)}
        >
          <div 
            style={{ 
              maxWidth: '460px', 
              width: '90%',
              padding: '36px 28px', 
              textAlign: 'center', 
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'rgba(255, 255, 255, 0.04)', 
              borderRadius: '24px', 
              border: customAlert.type === 'danger' ? '1px solid rgba(239, 68, 68, 0.45)' : (customAlert.type === 'success' ? '1px solid rgba(34, 197, 94, 0.45)' : '1px solid rgba(168, 85, 247, 0.45)'), 
              boxShadow: customAlert.type === 'danger' ? '0 20px 50px rgba(239, 68, 68, 0.25)' : '0 20px 50px rgba(168, 85, 247, 0.25)', 
              backdropFilter: 'blur(20px)',
              WebkitBackdropFilter: 'blur(20px)'
            }} 
            onClick={e => e.stopPropagation()}
          >
            <div style={{ fontSize: '3.2rem', marginBottom: '14px', filter: 'drop-shadow(0 4px 12px rgba(0,0,0,0.5))', textAlign: 'center' }}>
              {customAlert.icon || '⚠️'}
            </div>
            
            <h3 style={{ textAlign: 'center', display: 'block', width: '100%', color: customAlert.type === 'danger' ? '#ef4444' : (customAlert.type === 'success' ? '#22c55e' : '#ffffff'), fontSize: '1.4rem', fontWeight: '800', marginBottom: '12px' }}>
              {customAlert.title}
            </h3>
            
            <div style={{ textAlign: 'center', display: 'block', width: '100%', color: '#e2e8f0', fontSize: '0.92rem', lineHeight: '1.55', marginBottom: '28px', whiteSpace: 'pre-line' }}>
              {customAlert.message}
            </div>

            <div style={{ display: 'flex', gap: '12px', justifyContent: 'center' }}>
              {customAlert.onConfirm ? (
                <>
                  <button 
                    className="button secondary" 
                    style={{ flex: 1, padding: '12px', borderRadius: '12px', background: 'rgba(255, 255, 255, 0.08)', color: '#cbd5e1', border: '1px solid rgba(255, 255, 255, 0.15)' }}
                    onClick={() => setCustomAlert(null)}
                  >
                    {customAlert.cancelText || 'Cancel'}
                  </button>
                  <button 
                    className="button" 
                    style={{ 
                      flex: 1, 
                      padding: '12px', 
                      borderRadius: '12px', 
                      background: customAlert.type === 'danger' ? 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)' : 'linear-gradient(135deg, #a855f7 0%, #06b6d4 100%)', 
                      color: '#ffffff', 
                      border: 'none', 
                      fontWeight: 'bold',
                      boxShadow: '0 4px 15px rgba(0,0,0,0.3)'
                    }}
                    onClick={() => {
                      const cb = customAlert.onConfirm;
                      setCustomAlert(null);
                      if (cb) cb();
                    }}
                  >
                    {customAlert.confirmText || 'Confirm'}
                  </button>
                </>
              ) : (
                <button 
                  className="button" 
                  style={{ 
                    width: '100%', 
                    padding: '13px', 
                    borderRadius: '12px', 
                    background: customAlert.type === 'danger' ? 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)' : (customAlert.type === 'success' ? 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)' : 'linear-gradient(135deg, #a855f7 0%, #06b6d4 100%)'), 
                    color: '#ffffff', 
                    border: 'none', 
                    fontWeight: 'bold',
                    fontSize: '0.95rem'
                  }}
                  onClick={() => setCustomAlert(null)}
                >
                  {customAlert.confirmText || 'Got It →'}
                </button>
              )}
            </div>
          </div>
        </div>
      )}

      {isTourActive && (() => {
        const currentSteps = activeTourType === 'schedule' ? SCHEDULE_TOUR_STEPS : TOUR_STEPS;
        const currentStepIndex = activeTourType === 'schedule' ? scheduleTourStep : tourStep;
        const currentStepData = currentSteps[currentStepIndex] || {};
        const setCurrentStep = activeTourType === 'schedule' ? setScheduleTourStep : setTourStep;

        return (
          <>
            <div className="cloxel-tour-backdrop" onClick={handleCloseTour} />

            {spotlightRect && (
              <div 
                className="tour-spotlight-box"
                style={{
                  left: `${spotlightRect.left - 8}px`,
                  top: `${spotlightRect.top - 8}px`,
                  width: `${spotlightRect.width + 16}px`,
                  height: `${spotlightRect.height + 16}px`
                }}
              >
                <div 
                  className="tour-spotlight-tag"
                  style={spotlightRect.top < 50 ? { bottom: '-34px', top: 'auto' } : { top: '-34px', bottom: 'auto' }}
                >
                  <span className="tour-spotlight-tag-pulse" />
                  {currentStepData.badge || 'Target Element'}
                </div>
              </div>
            )}

            {(() => {
              const { cardStyle, arrowDir } = getTourPlacement();
              return (
                <div 
                  className="tour-card" 
                  style={cardStyle} 
                  onClick={e => e.stopPropagation()}
                >
                  {arrowDir && <div className={`tour-card-arrow tour-card-arrow-${arrowDir}`} />}
                  
                  <div className="tour-card-header">
                    <span className="tour-step-badge">
                      {currentStepData.badge || `Step ${currentStepIndex + 1} of ${currentSteps.length}`}
                    </span>
                    <button className="tour-close-btn" onClick={handleCloseTour} title="Close Tour">×</button>
                  </div>

                  <h3 className="tour-card-title">
                    <span>{currentStepData.icon}</span>
                    <span>{currentStepData.title}</span>
                  </h3>

                  <p className="tour-card-desc">
                    {currentStepData.description}
                  </p>

                  <div className="tour-card-footer">
                    <div className="tour-dots-container">
                      {currentSteps.map((_, idx) => (
                        <div 
                          key={idx} 
                          className={`tour-dot ${idx === currentStepIndex ? 'active' : ''}`}
                          onClick={() => setCurrentStep(idx)}
                          style={{ cursor: 'pointer' }}
                          title={`Go to step ${idx + 1}`}
                        />
                      ))}
                    </div>

                    <div className="tour-actions">
                      <button 
                        type="button" 
                        className="tour-btn-secondary" 
                        onClick={handleCloseTour}
                        style={{ marginRight: '4px' }}
                      >
                        Skip
                      </button>

                      {currentStepIndex > 0 && (
                        <button 
                          type="button" 
                          className="tour-btn-secondary" 
                          onClick={handlePrevTourStep}
                        >
                          ← Back
                        </button>
                      )}

                      <button 
                        type="button" 
                        className="tour-btn-primary" 
                        onClick={handleNextTourStep}
                      >
                        {currentStepIndex === currentSteps.length - 1 ? '🎉 Done / Start! 🚀' : 'Next →'}
                      </button>
                    </div>
                  </div>
                </div>
              );
            })()}
          </>
        );
      })()}
    </div>
  );
}

export default App;
