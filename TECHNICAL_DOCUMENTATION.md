# 📚 AI Resume Reader - Technical Documentation

**Version:** 1.0.0  
**Last Updated:** February 9, 2026  
**Author:** Technical Analysis by GitHub Copilot

---

## 📖 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Authentication System](#authentication-system)
3. [Resume Processing Pipeline](#resume-processing-pipeline)
4. [Dynamic LLM Configuration](#dynamic-llm-configuration)
5. [Database Design](#database-design)
6. [Security Implementation](#security-implementation)
7. [Logging & Error Handling](#logging--error-handling)
8. [Deployment Architecture](#deployment-architecture)
9. [API Endpoints Reference](#api-endpoints-reference)
10. [Code Structure & Patterns](#code-structure--patterns)
11. [Environment Configuration](#environment-configuration)
12. [Testing & Debugging](#testing--debugging)

---

## 🏗️ Architecture Overview

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    REACT FRONTEND                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  Auth Forms  │  │ Chat UI      │  │ Admin Panel  │ │
│  │ (Login/Reg)  │  │ (File Upload)│  │ (Settings)   │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
│         │                  │                  │         │
└─────────┼──────────────────┼──────────────────┼─────────┘
          │                  │                  │
          │    JWT Token     │                  │
          │    Authorization │                  │
          ▼                  ▼                  ▼
┌──────────────────────────────────────────────────────────┐
│                  FASTAPI BACKEND                         │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Middleware Layer                                  │ │
│  │  • Request Logging                                 │ │
│  │  • Error Handling                                  │ │
│  │  • CORS Configuration                              │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │  API Routes (v1)                                   │ │
│  │  /auth │ /resume │ /admin │ /settings │ /health   │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Business Logic Layer                              │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐    │ │
│  │  │   OCR    │  │   LLM    │  │    Resume    │    │ │
│  │  │ Service  │  │ Service  │  │    Parser    │    │ │
│  │  └──────────┘  └──────────┘  └──────────────┘    │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Data Access Layer (CRUD)                          │ │
│  │  • User Operations                                 │ │
│  │  • Resume Operations                               │ │
│  │  • Settings Operations                             │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────┬────────────────────────────────────┘
                      │
                      │ SQLAlchemy ORM
                      ▼
┌──────────────────────────────────────────────────────────┐
│              SQLite DATABASE                             │
│  ┌──────────┐  ┌──────────┐  ┌────────────────────┐    │
│  │  users   │  │ resumes  │  │ system_settings    │    │
│  └──────────┘  └──────────┘  └────────────────────┘    │
└──────────────────────────────────────────────────────────┘
         │                │                │
    ┌────▼────┐     ┌────▼────┐     ┌────▼─────┐
    │  Groq   │     │ Gemini  │     │ OpenAI   │
    │   API   │     │   API   │     │   API    │
    └─────────┘     └─────────┘     └──────────┘
```

### Technology Stack

**Backend:**
- **FastAPI** - Modern Python web framework with automatic OpenAPI docs
- **SQLAlchemy** - ORM for database operations
- **Pydantic** - Data validation and serialization
- **Loguru** - Advanced logging with structured outputs
- **pytesseract** - OCR for image files
- **PyMuPDF (fitz)** - PDF text extraction
- **cryptography** - Fernet encryption for API keys
- **python-jose** - JWT token handling
- **passlib** - Password hashing with bcrypt

**Frontend:**
- **React 18** - UI library with hooks
- **React Router** - Client-side routing
- **Axios** - HTTP client for API communication
- **CSS3** - Custom styling with flexbox/grid

**Infrastructure:**
- **Docker** - Containerization
- **Docker Compose** - Local development orchestration
- **Nginx** - Reverse proxy and SSL termination
- **AWS ECS/Fargate** - Container orchestration
- **AWS ECR** - Container registry
- **AWS Secrets Manager** - Secure credential storage

---

## 🔐 Authentication System

### Authentication Flow

#### 1. User Registration

**Frontend → Backend Flow:**

```javascript
// Frontend: components/Auth/Register.jsx
const handleRegister = async (email, username, password) => {
  const response = await axios.post('/api/v1/auth/register', {
    email, username, password
  });
  // Returns: { id, email, username, is_active: false, is_admin: false }
}
```

**Backend Process:**

```python
# File: backend/app/api/v1/endpoints/auth.py

@router.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    # 1. Check if email/username exists
    existing = user_crud.get_user_by_email(db, email)
    if existing:
        raise HTTPException(400, "Email already registered")
    
    # 2. Hash password
    hashed_password = get_password_hash(user.password)
    
    # 3. Create user (inactive by default - requires admin approval)
    new_user = user_crud.create_user(
        db, 
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        is_active=False  # ← Security: Admin must activate
    )
    
    return new_user
```

**Password Hashing:**

```python
# File: backend/app/core/security.py

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    Bcrypt hashing with automatic salt generation.
    
    Example:
    password = "mypassword123"
    hash = "$2b$12$KIXgN..." (60 chars)
    
    - Salt is random per password
    - Computationally expensive (prevents brute force)
    - One-way function (cannot be reversed)
    """
    return pwd_context.hash(password)
```

#### 2. User Login

**Backend Process:**

```python
# File: backend/app/api/v1/endpoints/auth.py

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm, db: Session):
    # 1. Fetch user by username
    user = user_crud.get_user_by_username(db, form_data.username)
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    # 2. Verify password
    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")
    
    # 3. Check if active
    if not user.is_active:
        raise HTTPException(403, "Account not activated")
    
    # 4. Create JWT token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "is_admin": user.is_admin
        }
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
```

**JWT Token Structure:**

```python
# File: backend/app/core/security.py

def create_access_token(data: dict, expires_delta: timedelta = None):
    """
    Creates a JWT token with payload and expiration.
    
    Token Structure:
    {
        "sub": "user_id",      # Subject (user identifier)
        "email": "user@email", # User email
        "is_admin": false,     # Admin flag
        "exp": 1707523200      # Expiration timestamp
    }
    
    Signed with HS256 using SECRET_KEY
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=30))
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm="HS256"
    )
    return encoded_jwt
```

#### 3. Protected Route Access

**Dependency Injection Pattern:**

```python
# File: backend/app/api/v1/endpoints/auth.py

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Extracts and validates JWT token from Authorization header.
    
    Header format: "Authorization: Bearer <token>"
    """
    # 1. Decode token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(401, "Invalid token")
    
    # 2. Extract user ID
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(401, "Invalid token payload")
    
    # 3. Fetch user from database
    user = user_crud.get_user(db, user_id)
    if not user:
        raise HTTPException(401, "User not found")
    
    # 4. Check if active
    if not user.is_active:
        raise HTTPException(403, "Account inactive")
    
    return user

# Usage in endpoints:
@router.get("/protected")
def protected_endpoint(current_user = Depends(get_current_user)):
    return {"message": f"Hello {current_user.username}"}
```

**Admin-Only Protection:**

```python
def get_current_admin_user(
    current_user = Depends(get_current_user)
):
    """Additional check for admin privileges."""
    if not current_user.is_admin:
        raise HTTPException(403, "Admin access required")
    return current_user
```

### Frontend Authentication Context

```javascript
// File: frontend/src/context/AuthContext.jsx

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  
  // Set token in axios defaults
  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUserProfile(); // Get user details
    }
  }, [token]);
  
  const login = async (username, password) => {
    const response = await axios.post('/api/v1/auth/login', {
      username, password
    });
    const { access_token } = response.data;
    
    // Store token
    localStorage.setItem('token', access_token);
    setToken(access_token);
  };
  
  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated }}>
      {children}
    </AuthContext.Provider>
  );
};
```

---

## 📄 Resume Processing Pipeline

### Complete Flow Overview

```
┌────────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│   User     │───▶│  Upload  │───▶│   OCR    │───▶│   LLM    │───▶│ Display  │
│  Uploads   │    │   File   │    │ Extract  │    │  Parse   │    │  Table   │
└────────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
   (Resume)        (Validate)      (Get Text)     (Structure)      (Frontend)
```

### Step 1: File Upload

**Frontend Component:**

```javascript
// File: frontend/src/components/Chat/FileUpload.jsx

const handleFileUpload = async (file) => {
  // Validation
  const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg'];
  if (!allowedTypes.includes(file.type)) {
    alert('Invalid file type');
    return;
  }
  
  const maxSize = 10 * 1024 * 1024; // 10MB
  if (file.size > maxSize) {
    alert('File too large');
    return;
  }
  
  // Create FormData
  const formData = new FormData();
  formData.append('file', file);
  
  // Upload
  const response = await axios.post('/api/v1/resume/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  
  return response.data;
};
```

### Step 2: Backend Receives and Validates

**API Endpoint:**

```python
# File: backend/app/api/v1/endpoints/resume.py

@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Handles resume upload and processing.
    
    Process:
    1. Validate file type and size
    2. Save with unique filename
    3. Create database record
    4. Extract text via OCR
    5. Parse with LLM
    6. Update record and return results
    """
    
    # 1. VALIDATION
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ['.pdf', '.png', '.jpg', '.jpeg']:
        raise HTTPException(400, "Invalid file type")
    
    # Check file size (read to end, then reset)
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(400, "File too large")
    
    # 2. SAVE FILE
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = Path(settings.UPLOAD_DIR) / unique_filename
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    logger.info(f"File saved: {file_path} ({file_size} bytes)")
    
    # 3. CREATE DATABASE RECORD
    resume = resume_crud.create_resume(
        db,
        user_id=current_user.id,
        filename=file.filename,
        file_path=str(file_path)
    )
    
    try:
        # 4. OCR EXTRACTION
        extracted_text = ocr_service.extract_text(str(file_path))
        
        if len(extracted_text.strip()) < 10:
            raise ValueError("Insufficient text extracted")
        
        # 5. LLM PARSING
        resume_parser = ResumeParser(db)  # Gets LLM config from DB
        parsed_data = resume_parser.parse_resume(extracted_text)
        
        # 6. UPDATE RECORD
        resume_crud.update_resume(
            db,
            resume_id=resume.id,
            extracted_text=extracted_text,
            parsed_data=parsed_data,
            status="completed"
        )
        
        logger.info(f"Resume {resume.id} processed successfully")
        
        return ResumeUploadResponse(
            success=True,
            message="Resume processed successfully",
            resume_id=resume.id,
            data=parsed_data
        )
        
    except Exception as e:
        # Update status to failed
        resume_crud.update_resume(db, resume.id, status="failed")
        logger.error(f"Resume processing failed: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(500, f"Processing failed: {str(e)}")
```

### Step 3: OCR Extraction

**Service Implementation:**

```python
# File: backend/app/services/ocr_service.py

class OCRService:
    """
    Handles text extraction from PDF and images.
    Uses hybrid approach for PDFs.
    """
    
    @staticmethod
    def extract_from_pdf(file_path: str) -> str:
        """
        PDF extraction with fallback strategy.
        
        Strategy:
        1. Try native text extraction (fast, works for text-based PDFs)
        2. If low text content, use OCR (for scanned PDFs)
        """
        doc = fitz.open(file_path)  # PyMuPDF
        text = ""
        
        for page_num, page in enumerate(doc):
            # Try native extraction
            page_text = page.get_text()
            
            # Low text content indicates scanned page
            if len(page_text.strip()) < 50:
                logger.info(f"Page {page_num + 1}: Using OCR fallback")
                
                # Convert page to image
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x scale
                img = Image.frombytes(
                    "RGB", 
                    [pix.width, pix.height], 
                    pix.samples
                )
                
                # Apply OCR
                page_text = pytesseract.image_to_string(
                    img,
                    config='--oem 3 --psm 6'  # OCR Engine Mode 3, Page Segmentation 6
                )
            
            text += page_text + "\n"
        
        doc.close()
        logger.info(f"Extracted {len(text)} characters from PDF")
        return text.strip()
    
    @staticmethod
    def extract_from_image(file_path: str) -> str:
        """Direct OCR for image files."""
        image = Image.open(file_path)
        
        # Preprocessing for better OCR
        # Convert to grayscale
        image = image.convert('L')
        
        # OCR
        text = pytesseract.image_to_string(image)
        logger.info(f"Extracted {len(text)} characters from image")
        return text.strip()
    
    @classmethod
    def extract_text(cls, file_path: str) -> str:
        """
        Auto-detect and extract based on file extension.
        """
        ext = Path(file_path).suffix.lower()
        
        if ext == '.pdf':
            return cls.extract_from_pdf(file_path)
        elif ext in ['.png', '.jpg', '.jpeg']:
            return cls.extract_from_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
```

**OCR Configuration:**

Tesseract OCR modes:
- `--oem 3`: Use default OCR Engine Mode (LSTM neural networks)
- `--psm 6`: Assume uniform block of text (good for resumes)

### Step 4: LLM Parsing

**Resume Parser Service:**

```python
# File: backend/app/services/resume_parser.py

class ResumeParser:
    """
    Parses resume text using LLM.
    Gets provider configuration from database (dynamic switching).
    """
    
    def __init__(self, db: Session):
        """
        Initialize with database session to fetch LLM config.
        
        This is the KEY to dynamic provider switching!
        """
        from app.crud import settings as settings_crud
        
        # Fetch active LLM provider and API key from database
        llm_config = settings_crud.get_active_llm_config(db)
        
        # Initialize LLM service with dynamic provider
        self.llm = LLMService(
            provider=llm_config["provider"],  # 'groq', 'gemini', or 'openai'
            api_key=llm_config["api_key"]     # Decrypted API key
        )
        
        logger.info(f"ResumeParser initialized with: {llm_config['provider']}")
    
    def parse_resume(self, text: str) -> dict:
        """
        Extract structured data from resume text.
        
        Uses careful prompt engineering to get consistent JSON output.
        """
        prompt = self._build_parsing_prompt(text)
        
        # Generate with low temperature for consistency
        response = self.llm.generate(prompt, temperature=0.1)
        
        # Clean response (handle markdown code blocks)
        parsed_data = self._extract_json(response)
        
        # Validate schema
        self._validate_resume_data(parsed_data)
        
        return parsed_data
    
    def _build_parsing_prompt(self, text: str) -> str:
        """
        Constructs prompt for LLM.
        
        Key aspects:
        - Clear instructions
        - Exact JSON schema
        - Handling of missing data
        """
        return f"""
You are an expert resume parser. Extract the following information from the resume text below.

IMPORTANT: Return ONLY a valid JSON object. Do not include any explanations or markdown.

Required JSON structure:
{{
    "name": "Full name of candidate",
    "email": "Email address",
    "phone": "Phone number",
    "skills": ["skill1", "skill2", "skill3"],
    "years_of_experience": "X years" or "X months",
    "education": ["Degree, Major, Institution", "..."],
    "current_job": "Current or most recent job title",
    "companies": ["Company1", "Company2"],
    "linkedin": "LinkedIn URL if found",
    "certifications": ["Certification1", "Certification2"],
    "location": "City, State/Country"
}}

Rules:
- Use null for missing string fields
- Use [] for missing array fields
- Extract skills comprehensively (technical and soft skills)
- For experience, calculate total years from work history
- Include all previous companies

Resume Text:
---
{text}
---

JSON Output:
"""
    
    def _extract_json(self, response: str) -> dict:
        """
        Extracts JSON from LLM response.
        Handles markdown code blocks and extra text.
        """
        # Remove markdown code blocks if present
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0]
        elif "```" in response:
            response = response.split("```")[1].split("```")[0]
        
        response = response.strip()
        
        # Parse JSON
        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error: {str(e)}")
            logger.error(f"Response: {response}")
            raise ValueError(f"LLM returned invalid JSON: {str(e)}")
    
    def _validate_resume_data(self, data: dict):
        """Validates that all required fields are present."""
        required_fields = [
            "name", "email", "phone", "skills", "years_of_experience",
            "education", "current_job", "companies"
        ]
        
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
```

### Step 5: LLM Service (Provider Abstraction)

**Factory Pattern Implementation:**

```python
# File: backend/app/services/llm_service.py

class LLMProvider(ABC):
    """Abstract base class for all LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        pass


class GroqProvider(LLMProvider):
    """Groq LLM provider - FREE and FAST!"""
    
    def __init__(self, api_key: str):
        from groq import Groq
        self.client = Groq(api_key=api_key)
        logger.info("Groq provider initialized")
    
    def generate(self, prompt: str, model: str = "llama-3.3-70b-versatile", **kwargs):
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            **kwargs
        )
        return response.choices[0].message.content


class GeminiProvider(LLMProvider):
    """Google Gemini provider."""
    
    def __init__(self, api_key: str):
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        logger.info("Gemini provider initialized")
    
    def generate(self, prompt: str, **kwargs):
        response = self.model.generate_content(prompt)
        return response.text


class OpenAIProvider(LLMProvider):
    """OpenAI provider."""
    
    def __init__(self, api_key: str):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)
        logger.info("OpenAI provider initialized")
    
    def generate(self, prompt: str, model: str = "gpt-3.5-turbo", **kwargs):
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            **kwargs
        )
        return response.choices[0].message.content


class LLMService:
    """
    Main LLM service with provider abstraction.
    
    This class implements the Factory Pattern to dynamically
    instantiate the correct provider based on configuration.
    """
    
    def __init__(self, provider: str, api_key: str):
        """
        Initialize LLM service.
        
        Args:
            provider: 'groq', 'gemini', or 'openai'
            api_key: API key for the provider
        """
        self.provider_map = {
            "groq": GroqProvider,
            "gemini": GeminiProvider,
            "openai": OpenAIProvider,
        }
        
        if provider not in self.provider_map:
            raise ValueError(f"Unsupported provider: {provider}")
        
        # Dynamically instantiate provider
        provider_class = self.provider_map[provider]
        self.provider = provider_class(api_key)
        
        logger.info(f"LLMService initialized with: {provider}")
    
    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate text completion.
        
        Delegates to the active provider.
        """
        return self.provider.generate(prompt, **kwargs)
```

### Step 6: Display Results

**Frontend Table Display:**

```javascript
// File: frontend/src/components/Chat/MessageBubble.jsx

const ResumeTable = ({ data }) => {
  return (
    <div className="resume-table">
      <table>
        <thead>
          <tr>
            <th>Field</th>
            <th>Value</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Name</strong></td>
            <td>{data.name || 'N/A'}</td>
          </tr>
          <tr>
            <td><strong>Email</strong></td>
            <td>{data.email || 'N/A'}</td>
          </tr>
          <tr>
            <td><strong>Phone</strong></td>
            <td>{data.phone || 'N/A'}</td>
          </tr>
          <tr>
            <td><strong>Skills</strong></td>
            <td>{data.skills?.join(', ') || 'N/A'}</td>
          </tr>
          <tr>
            <td><strong>Experience</strong></td>
            <td>{data.years_of_experience || 'N/A'}</td>
          </tr>
          <tr>
            <td><strong>Education</strong></td>
            <td>
              {data.education?.map((edu, i) => (
                <div key={i}>{edu}</div>
              ))}
            </td>
          </tr>
          <tr>
            <td><strong>Current Job</strong></td>
            <td>{data.current_job || 'N/A'}</td>
          </tr>
          <tr>
            <td><strong>Companies</strong></td>
            <td>{data.companies?.join(', ') || 'N/A'}</td>
          </tr>
          {data.linkedin && (
            <tr>
              <td><strong>LinkedIn</strong></td>
              <td><a href={data.linkedin} target="_blank">{data.linkedin}</a></td>
            </tr>
          )}
          {data.certifications?.length > 0 && (
            <tr>
              <td><strong>Certifications</strong></td>
              <td>{data.certifications.join(', ')}</td>
            </tr>
          )}
          {data.location && (
            <tr>
              <td><strong>Location</strong></td>
              <td>{data.location}</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
};
```

---

## ⚙️ Dynamic LLM Configuration

### The Game-Changer Feature

**Traditional Approach (Static):**
```python
# Environment variable - requires server restart to change
LLM_PROVIDER = os.getenv("LLM_PROVIDER")
API_KEY = os.getenv("GROQ_API_KEY")
```

**Our Approach (Dynamic):**
```python
# Database-driven - changes take effect immediately!
llm_config = get_active_llm_config(db)
llm = LLMService(provider=llm_config["provider"], 
                 api_key=llm_config["api_key"])
```

### How It Works

#### 1. Database Schema

```python
# File: backend/app/models/system_settings.py

class SystemSettings(Base):
    """
    Stores system configuration in database.
    
    Predefined keys:
    - 'active_llm_provider': Current provider ('groq'|'gemini'|'openai')
    - 'groq_api_key': Encrypted Groq API key
    - 'gemini_api_key': Encrypted Gemini API key
    - 'openai_api_key': Encrypted OpenAI API key
    """
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=True, index=True)
    setting_value = Column(Text, nullable=True)  # Encrypted for API keys
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

#### 2. Encryption System

**Fernet Symmetric Encryption:**

```python
# File: backend/app/core/encryption.py

from cryptography.fernet import Fernet
import hashlib
import base64

def _get_encryption_key():
    """
    Derives encryption key from app SECRET_KEY.
    
    Process:
    1. Hash SECRET_KEY with SHA256 (32 bytes)
    2. Base64 encode for Fernet compatibility
    
    This means the encryption key is derived from SECRET_KEY,
    so as long as SECRET_KEY doesn't change, we can always
    decrypt our stored keys.
    """
    key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return base64.urlsafe_b64encode(key)


def encrypt_api_key(api_key: str) -> str:
    """
    Encrypts API key for secure storage.
    
    Example:
    Input:  "gsk_abc123..."
    Output: "gAAAAABl..."  (base64 encrypted bytes)
    """
    if not api_key:
        return ""
    
    fernet = Fernet(_get_encryption_key())
    encrypted = fernet.encrypt(api_key.encode())
    return encrypted.decode()


def decrypt_api_key(encrypted_key: str) -> str:
    """
    Decrypts API key for use.
    
    This happens every time we need to use the API key.
    """
    if not encrypted_key:
        return ""
    
    try:
        fernet = Fernet(_get_encryption_key())
        decrypted = fernet.decrypt(encrypted_key.encode())
        return decrypted.decode()
    except Exception as e:
        logger.error(f"Decryption failed: {str(e)}")
        raise ValueError("Failed to decrypt API key")
```

**Security Benefits:**
- API keys never stored in plaintext
- Encryption key derived from SECRET_KEY (never stored separately)
- Fernet provides authenticated encryption (integrity + confidentiality)
- If database is compromised, keys are still safe without SECRET_KEY

#### 3. Admin UI for Configuration

**Frontend Form:**

```javascript
// File: frontend/src/components/Admin/SystemSettings.jsx

const SystemSettings = () => {
  const [settings, setSettings] = useState({
    active_llm_provider: 'groq',
    groq_api_key: '***masked***',
    gemini_api_key: '***masked***',
    openai_api_key: '***masked***'
  });
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Only send keys that were changed (not masked)
    const payload = {
      active_llm_provider: settings.active_llm_provider,
      groq_api_key: settings.groq_api_key.startsWith('***') 
        ? '' 
        : settings.groq_api_key,
      gemini_api_key: settings.gemini_api_key.startsWith('***') 
        ? '' 
        : settings.gemini_api_key,
      openai_api_key: settings.openai_api_key.startsWith('***') 
        ? '' 
        : settings.openai_api_key
    };
    
    await api.updateSystemSettings(payload);
    alert('Settings updated! Changes take effect immediately.');
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <div className="provider-selection">
        <label>
          <input 
            type="radio" 
            value="groq"
            checked={settings.active_llm_provider === 'groq'}
            onChange={(e) => setSettings({
              ...settings, 
              active_llm_provider: e.target.value
            })}
          />
          Groq (FREE - Recommended)
        </label>
        <label>
          <input type="radio" value="gemini" ... />
          Google Gemini
        </label>
        <label>
          <input type="radio" value="openai" ... />
          OpenAI
        </label>
      </div>
      
      <div className="api-keys">
        <input
          type="password"
          placeholder="Groq API Key"
          value={settings.groq_api_key}
          onChange={(e) => setSettings({
            ...settings,
            groq_api_key: e.target.value
          })}
        />
        {/* Similar for gemini and openai */}
      </div>
      
      <button type="submit">Save Settings</button>
    </form>
  );
};
```

**Key UX Features:**
- Existing keys are masked (`***masked***`)
- Only changed keys are sent to backend
- Radio button for active provider
- Real-time validation
- Success/error messages

#### 4. Backend Settings API

```python
# File: backend/app/api/v1/endpoints/settings.py

@router.get("/settings")
def get_settings(
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Returns current settings with masked API keys.
    
    Admin can see which provider is active and that keys
    are set, but not the actual key values.
    """
    active_provider = settings_crud.get_setting(db, "active_llm_provider")
    
    settings_dict = {
        "active_llm_provider": active_provider.setting_value if active_provider else "groq",
        "groq_api_key": "***masked***" if settings_crud.get_setting(db, "groq_api_key") else "",
        "gemini_api_key": "***masked***" if settings_crud.get_setting(db, "gemini_api_key") else "",
        "openai_api_key": "***masked***" if settings_crud.get_setting(db, "openai_api_key") else ""
    }
    
    return settings_dict


@router.post("/settings")
def update_settings(
    settings: SettingsUpdate,
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Updates system settings with new values.
    
    Process:
    1. Update active provider
    2. Encrypt and store any new API keys
    3. Skip keys that weren't changed (empty string)
    """
    # Update active provider
    settings_crud.upsert_setting(
        db, 
        "active_llm_provider", 
        settings.active_llm_provider
    )
    
    # Update API keys (only if provided)
    if settings.groq_api_key:
        encrypted = encrypt_api_key(settings.groq_api_key)
        settings_crud.upsert_setting(db, "groq_api_key", encrypted)
    
    if settings.gemini_api_key:
        encrypted = encrypt_api_key(settings.gemini_api_key)
        settings_crud.upsert_setting(db, "gemini_api_key", encrypted)
    
    if settings.openai_api_key:
        encrypted = encrypt_api_key(settings.openai_api_key)
        settings_crud.upsert_setting(db, "openai_api_key", encrypted)
    
    logger.info(f"Settings updated by admin: {current_user.username}")
    
    return {"message": "Settings updated successfully"}
```

#### 5. Retrieval in Resume Parser

**This is where the magic happens:**

```python
# File: backend/app/crud/settings.py

def get_active_llm_config(db: Session) -> dict:
    """
    Gets active provider and its decrypted API key.
    
    This is called by ResumeParser every time a resume is processed.
    Changes in database take effect immediately!
    
    Returns:
        dict: {
            "provider": "groq",
            "api_key": "gsk_decrypted_key_here"
        }
    """
    # 1. Get active provider
    provider_setting = get_setting(db, "active_llm_provider")
    if not provider_setting:
        raise ValueError("No active LLM provider configured")
    
    provider = provider_setting.setting_value
    
    # 2. Get corresponding API key
    key_setting = get_setting(db, f"{provider}_api_key")
    if not key_setting or not key_setting.setting_value:
        raise ValueError(f"No API key configured for {provider}")
    
    # 3. Decrypt API key
    api_key = decrypt_api_key(key_setting.setting_value)
    
    logger.info(f"Retrieved LLM config: provider={provider}")
    
    return {
        "provider": provider,
        "api_key": api_key
    }
```

**Usage in ResumeParser:**

```python
# File: backend/app/services/resume_parser.py

class ResumeParser:
    def __init__(self, db: Session):
        # This runs on EVERY resume upload
        # Gets the CURRENT settings from database
        llm_config = settings_crud.get_active_llm_config(db)
        
        # Dynamically creates the correct provider
        self.llm = LLMService(
            provider=llm_config["provider"],
            api_key=llm_config["api_key"]
        )
```

### Benefits of This Approach

1. **No Restart Required** - Settings changes are immediate
2. **Security** - API keys encrypted at rest
3. **Flexibility** - Easy to add new providers
4. **Audit Trail** - All changes logged with admin username
5. **User Experience** - Admin can test different providers easily
6. **Cost Optimization** - Can switch to free providers when needed

---

## 💾 Database Design

### Entity Relationship Diagram

```
┌─────────────────────────────────────────┐
│             users                       │
├─────────────────────────────────────────┤
│ id (PK)         INTEGER                 │
│ email           VARCHAR(255) UNIQUE     │
│ username        VARCHAR(100) UNIQUE     │
│ hashed_password VARCHAR(255)            │
│ is_active       BOOLEAN (default False) │
│ is_admin        BOOLEAN (default False) │
│ created_at      TIMESTAMP               │
└────────────┬────────────────────────────┘
             │
             │ 1:N
             │
┌────────────▼────────────────────────────┐
│            resumes                      │
├─────────────────────────────────────────┤
│ id (PK)         INTEGER                 │
│ user_id (FK)    INTEGER → users(id)     │
│ filename        VARCHAR(500)            │
│ file_path       TEXT                    │
│ extracted_text  TEXT                    │
│ parsed_data     JSON                    │
│ status          VARCHAR(50)             │
│   ('processing'|'completed'|'failed')   │
│ created_at      TIMESTAMP               │
│ updated_at      TIMESTAMP               │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│        system_settings                  │
├─────────────────────────────────────────┤
│ id (PK)         INTEGER                 │
│ setting_key     VARCHAR(100) UNIQUE     │
│ setting_value   TEXT                    │
│ is_active       BOOLEAN                 │
│ updated_at      TIMESTAMP               │
└─────────────────────────────────────────┘
```

### Table Definitions

#### users Table

```python
# File: backend/app/models/user.py

class User(Base):
    """
    User model for authentication and authorization.
    
    Attributes:
        id: Primary key
        email: Unique email address
        username: Unique username
        hashed_password: Bcrypt hashed password
        is_active: Whether user can log in (admin approval required)
        is_admin: Whether user has admin privileges
        created_at: Account creation timestamp
    
    Relationships:
        resumes: One-to-many with Resume model
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=False)  # Requires admin activation
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
```

**Security Notes:**
- Passwords are NEVER stored in plain text
- `hashed_password` contains bcrypt hash (60 chars)
- `is_active=False` by default prevents unauthorized access
- Email and username have unique constraints

#### resumes Table

```python
# File: backend/app/models/resume.py

class Resume(Base):
    """
    Resume model for storing uploaded resumes and processing results.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        filename: Original filename from upload
        file_path: Server path to saved file
        extracted_text: Raw text from OCR
        parsed_data: Structured data from LLM (stored as JSON)
        status: Processing status
        created_at: Upload timestamp
        updated_at: Last modification timestamp
    
    Relationships:
        user: Many-to-one with User model
    """
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(Text, nullable=False)
    extracted_text = Column(Text, nullable=True)
    parsed_data = Column(JSON, nullable=True)  # Structured resume data
    status = Column(
        String(50), 
        default="processing",  # 'processing' | 'completed' | 'failed'
        nullable=False
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    user = relationship("User", back_populates="resumes")
```

**parsed_data JSON Structure:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1-555-0123",
  "skills": ["Python", "React", "AWS"],
  "years_of_experience": "5 years",
  "education": ["BS Computer Science, MIT"],
  "current_job": "Senior Software Engineer",
  "companies": ["Google", "Microsoft"],
  "linkedin": "https://linkedin.com/in/johndoe",
  "certifications": ["AWS Certified"],
  "location": "San Francisco, CA"
}
```

#### system_settings Table

```python
# File: backend/app/models/system_settings.py

class SystemSettings(Base):
    """
    System settings for dynamic configuration.
    
    Key-value store for application settings.
    API keys are encrypted using Fernet before storage.
    
    Predefined Keys:
        - 'active_llm_provider': 'groq' | 'gemini' | 'openai'
        - 'groq_api_key': Encrypted API key
        - 'gemini_api_key': Encrypted API key
        - 'openai_api_key': Encrypted API key
    """
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=True, index=True, nullable=False)
    setting_value = Column(Text, nullable=True)  # Encrypted for sensitive data
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

### Database Operations (CRUD)

#### User CRUD

```python
# File: backend/app/crud/user.py

def create_user(db: Session, email: str, username: str, hashed_password: str):
    """Creates a new user (inactive by default)."""
    user = User(
        email=email,
        username=username,
        hashed_password=hashed_password,
        is_active=False,  # Admin must activate
        is_admin=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_email(db: Session, email: str):
    """Fetches user by email."""
    return db.query(User).filter(User.email == email).first()


def activate_user(db: Session, user_id: int):
    """Activates a user account (admin action)."""
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.is_active = True
        db.commit()
        db.refresh(user)
    return user
```

#### Resume CRUD

```python
# File: backend/app/crud/resume.py

def create_resume(db: Session, user_id: int, filename: str, file_path: str):
    """Creates a new resume record."""
    resume = Resume(
        user_id=user_id,
        filename=filename,
        file_path=file_path,
        status="processing"
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def update_resume(
    db: Session, 
    resume_id: int, 
    extracted_text: str = None,
    parsed_data: dict = None,
    status: str = None
):
    """Updates resume with processing results."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if resume:
        if extracted_text is not None:
            resume.extracted_text = extracted_text
        if parsed_data is not None:
            resume.parsed_data = parsed_data
        if status is not None:
            resume.status = status
        db.commit()
        db.refresh(resume)
    return resume


def get_user_resumes(db: Session, user_id: int):
    """Gets all resumes for a user."""
    return db.query(Resume).filter(Resume.user_id == user_id).all()
```

---

## 🔒 Security Implementation

### Security Layers

```
┌─────────────────────────────────────────┐
│  Layer 1: Transport Security (HTTPS)   │
│  - TLS/SSL encryption                   │
│  - Certificate validation               │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Layer 2: Authentication (JWT)          │
│  - Token-based auth                     │
│  - Stateless sessions                   │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Layer 3: Authorization (RBAC)          │
│  - Role-based access control            │
│  - User vs Admin permissions            │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Layer 4: Data Protection               │
│  - Password hashing (bcrypt)            │
│  - API key encryption (Fernet)          │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Layer 5: Input Validation              │
│  - Pydantic schemas                     │
│  - File type/size validation            │
└─────────────────────────────────────────┘
```

### 1. Password Security

**Hashing with Bcrypt:**

```python
# File: backend/app/core/security.py

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    Hashes password using bcrypt.
    
    Bcrypt Features:
    - Adaptive hashing (configurable rounds)
    - Built-in salt generation (per password)
    - Intentionally slow (prevents brute force)
    - Industry standard
    
    Example:
    Input:  "mypassword123"
    Output: "$2b$12$KIXgN.../..." (60 characters)
            ↑   ↑   ↑        ↑
           alg rounds salt  hash
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies password against hash.
    
    Process:
    1. Extract salt from stored hash
    2. Hash plain password with same salt
    3. Compare hashes (constant-time comparison)
    """
    return pwd_context.verify(plain_password, hashed_password)
```

**Why Bcrypt?**
- **Adaptive:** Can increase rounds as hardware improves
- **Salted:** Different hash for same password across users
- **Slow:** Takes ~100ms to hash (good for security, bad for attacks)
- **Proven:** Industry standard, extensively audited

### 2. JWT Token Security

**Token Creation:**

```python
# File: backend/app/core/security.py

from jose import jwt
from datetime import datetime, timedelta

def create_access_token(data: dict, expires_delta: timedelta = None):
    """
    Creates JWT token.
    
    Token Structure (before encoding):
    {
        "sub": "123",           # User ID
        "email": "user@test.com",
        "is_admin": false,
        "exp": 1707523200       # Expiration (Unix timestamp)
    }
    
    Algorithm: HS256 (HMAC with SHA-256)
    Secret: SECRET_KEY from environment
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm="HS256"
    )
    
    return encoded_jwt
```

**Token Validation:**

```python
def decode_token(token: str):
    """
    Decodes and validates JWT token.
    
    Validation checks:
    1. Signature verification (SECRET_KEY)
    2. Expiration check (exp claim)
    3. Structure validation
    
    Returns None if any validation fails.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload
    except JWTError as e:
        logger.warning(f"Token validation failed: {str(e)}")
        return None
```

**Security Considerations:**
- **Short-lived tokens** (30 minutes default)
- **Stateless** (no session storage needed)
- **Cannot be modified** (signature verification)
- **Automatically expire** (exp claim)

**Token Flow:**
```javascript
// Frontend stores token
localStorage.setItem('token', access_token);

// Frontend sends with every request
axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;

// Backend validates on each request
current_user = Depends(get_current_user)  // Validates token
```

### 3. API Key Encryption

**Fernet Encryption:**

```python
# File: backend/app/core/encryption.py

from cryptography.fernet import Fernet
import hashlib
import base64

def _get_encryption_key():
    """
    Derives encryption key from SECRET_KEY.
    
    Process:
    1. SHA256 hash of SECRET_KEY → 32 bytes
    2. Base64 encode → Fernet-compatible key
    
    This means:
    - Same SECRET_KEY = same encryption key
    - Lost SECRET_KEY = cannot decrypt keys
    - No separate key management needed
    """
    key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return base64.urlsafe_b64encode(key)


def encrypt_api_key(api_key: str) -> str:
    """
    Encrypts API key using Fernet.
    
    Fernet Features:
    - Symmetric encryption (same key for encrypt/decrypt)
    - Authenticated encryption (integrity + confidentiality)
    - Timestamp (can verify age)
    - Built-in key derivation
    
    Example:
    Input:  "gsk_abc123def456..."
    Output: "gAAAAABl9XYZ..."  (base64-encoded ciphertext)
    """
    if not api_key:
        return ""
    
    fernet = Fernet(_get_encryption_key())
    encrypted = fernet.encrypt(api_key.encode())
    return encrypted.decode()  # Return as string for database storage


def decrypt_api_key(encrypted_key: str) -> str:
    """
    Decrypts API key.
    
    Called every time we need to use the API key.
    """
    if not encrypted_key:
        return ""
    
    try:
        fernet = Fernet(_get_encryption_key())
        decrypted = fernet.decrypt(encrypted_key.encode())
        return decrypted.decode()
    except Exception as e:
        logger.error(f"Decryption failed: {str(e)}")
        raise ValueError("Failed to decrypt API key")
```

**Why Fernet?**
- **Authenticated:** Detects tampering
- **Simple:** High-level API, hard to misuse
- **Standard:** Based on AES-128 in CBC mode
- **Timestamped:** Can implement key rotation

### 4. CORS Configuration

```python
# File: backend/app/main.py

if settings.ENV == "production":
    # Production: Strict CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL],  # Only our frontend
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
        allow_headers=["*"],
    )
else:
    # Development: Permissive CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
```

### 5. Input Validation

**Pydantic Schemas:**

```python
# File: backend/app/schemas/user.py

from pydantic import BaseModel, EmailStr, validator

class UserCreate(BaseModel):
    """
    Schema for user registration.
    
    Pydantic automatically validates:
    - email is valid format
    - username is string
    - password meets requirements
    """
    email: EmailStr  # Validates email format
    username: str
    password: str
    
    @validator('username')
    def username_valid(cls, v):
        """Custom validation for username."""
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters')
        if not v.isalnum():
            raise ValueError('Username must be alphanumeric')
        return v
    
    @validator('password')
    def password_strong(cls, v):
        """Custom validation for password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain number')
        return v
```

**File Validation:**

```python
# File: backend/app/api/v1/endpoints/resume.py

@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    """
    Validates uploaded files.
    
    Checks:
    1. File extension (whitelist)
    2. File size (max 10MB)
    3. MIME type (optional, for extra security)
    """
    # Extension check
    ext = Path(file.filename).suffix.lower()
    allowed = ['.pdf', '.png', '.jpg', '.jpeg']
    if ext not in allowed:
        raise HTTPException(400, f"File type not allowed: {ext}")
    
    # Size check
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    
    max_size = 10 * 1024 * 1024  # 10MB
    if size > max_size:
        raise HTTPException(400, "File too large")
    
    # MIME type check (optional)
    allowed_mimes = ['application/pdf', 'image/png', 'image/jpeg']
    if file.content_type not in allowed_mimes:
        raise HTTPException(400, "Invalid content type")
```

### 6. SQL Injection Prevention

**SQLAlchemy ORM:**

```python
# SECURE: Using ORM (parameterized queries)
user = db.query(User).filter(User.email == email).first()

# What SQLAlchemy generates:
# SELECT * FROM users WHERE email = ?
# Parameters: ['user@example.com']

# INSECURE: Raw SQL with string formatting (DON'T DO THIS)
# query = f"SELECT * FROM users WHERE email = '{email}'"
# This is vulnerable to: ' OR '1'='1
```

**Key Point:** SQLAlchemy automatically parameterizes all queries, preventing SQL injection attacks.

### 7. Security Headers

```python
# File: backend/app/main.py

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """
    Adds security headers to all responses.
    """
    response = await call_next(request)
    
    # Prevent clickjacking
    response.headers["X-Frame-Options"] = "DENY"
    
    # Prevent MIME sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"
    
    # Enable XSS protection
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    # HSTS (HTTPS only)
    if settings.ENV == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    return response
```

---

## 📊 Logging & Error Handling

### Logging Architecture

**Loguru Setup:**

```python
# File: backend/app/core/logging_config.py

from loguru import logger
import sys

def setup_logging(log_level: str = "INFO", log_dir: str = "./logs"):
    """
    Configures Loguru logger.
    
    Features:
    - Colored console output
    - File rotation (daily)
    - Retention (7 days)
    - Full tracebacks with variable values
    - Structured logging format
    """
    # Remove default handler
    logger.remove()
    
    # Console handler (colored, human-readable)
    logger.add(
        sys.stdout,
        level=log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True
    )
    
    # File handler (JSON format, for parsing)
    logger.add(
        f"{log_dir}/app.log",
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}",
        rotation="1 day",      # New file every day
        retention="7 days",    # Keep for 7 days
        compression="zip",     # Compress old logs
        backtrace=True,        # Full traceback
        diagnose=True          # Variable values in errors
    )
    
    # Error-only file (critical issues)
    logger.add(
        f"{log_dir}/errors.log",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}",
        rotation="1 week",
        retention="30 days",
        backtrace=True,
        diagnose=True
    )
    
    logger.info(f"Logging initialized: level={log_level}, dir={log_dir}")
```

**Log Levels:**
- **DEBUG:** Detailed information for debugging
- **INFO:** General informational messages
- **WARNING:** Warning messages (something unexpected but handled)
- **ERROR:** Error messages (operation failed but app continues)
- **CRITICAL:** Critical errors (app may crash)

### Logging Usage

**Throughout the Application:**

```python
from loguru import logger

# Info logging
logger.info(f"User {user_id} uploaded resume: {filename}")

# Warning logging
if len(extracted_text) < 50:
    logger.warning(f"Low text extracted from {filename}: {len(extracted_text)} chars")

# Error logging with context
try:
    result = process_resume(file)
except Exception as e:
    logger.error(f"Resume processing failed for {filename}: {str(e)}")
    logger.error(traceback.format_exc())  # Full traceback
    raise

# Debug logging (only in DEBUG mode)
logger.debug(f"OCR config: {tesseract_config}")
logger.debug(f"LLM prompt: {prompt[:100]}...")
```

**Structured Logging:**

```python
# Context dictionary logging
logger.bind(
    user_id=user.id,
    resume_id=resume.id,
    action="resume_upload"
).info("Processing started")

# Output:
# 2026-02-09 10:30:45 | INFO | user_id=123 resume_id=456 action=resume_upload - Processing started
```

### Error Handling

#### Global Error Handler

```python
# File: backend/app/middleware/error_handler.py

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from loguru import logger
import traceback

async def global_error_handler(request: Request, exc: Exception):
    """
    Catches all unhandled exceptions.
    
    Logs full traceback and returns clean error to client.
    """
    # Log full error
    logger.error(f"Unhandled exception: {str(exc)}")
    logger.error(f"Request: {request.method} {request.url}")
    logger.error(traceback.format_exc())
    
    # Get error details
    if isinstance(exc, HTTPException):
        status_code = exc.status_code
        detail = exc.detail
    else:
        status_code = 500
        detail = "Internal server error"
        
        # In development, include exception details
        if settings.DEBUG:
            detail = f"{type(exc).__name__}: {str(exc)}"
    
    return JSONResponse(
        status_code=status_code,
        content={
            "error": True,
            "detail": detail,
            "type": type(exc).__name__
        }
    )
```

#### Validation Error Handler

```python
from fastapi.exceptions import RequestValidationError

async def validation_error_handler(request: Request, exc: RequestValidationError):
    """
    Handles Pydantic validation errors.
    
    Formats validation errors in user-friendly format.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join([str(loc) for loc in error["loc"]]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(f"Validation error: {errors}")
    
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "detail": "Validation error",
            "errors": errors
        }
    )
```

#### Service-Level Error Handling

```python
# File: backend/app/services/resume_parser.py

class ResumeParser:
    def parse_resume(self, text: str) -> dict:
        """
        Parses resume with comprehensive error handling.
        """
        try:
            # Build prompt
            prompt = self._build_parsing_prompt(text)
            
            # Call LLM
            try:
                response = self.llm.generate(prompt, temperature=0.1)
            except Exception as llm_error:
                logger.error(f"LLM API error: {str(llm_error)}")
                raise ValueError(f"LLM service unavailable: {str(llm_error)}")
            
            # Parse JSON
            try:
                parsed_data = self._extract_json(response)
            except json.JSONDecodeError as json_error:
                logger.error(f"JSON parse error: {str(json_error)}")
                logger.error(f"LLM response: {response}")
                raise ValueError("LLM returned invalid JSON format")
            
            # Validate schema
            try:
                self._validate_resume_data(parsed_data)
            except ValueError as val_error:
                logger.error(f"Validation error: {str(val_error)}")
                raise ValueError(f"Invalid resume data structure: {str(val_error)}")
            
            return parsed_data
            
        except Exception as e:
            # Log full context
            logger.error(f"Resume parsing failed")
            logger.error(f"Text length: {len(text)}")
            logger.error(f"Error: {str(e)}")
            logger.error(traceback.format_exc())
            raise
```

### Request Logging Middleware

```python
# File: backend/app/middleware/logging_middleware.py

import time
from loguru import logger

async def log_requests(request: Request, call_next):
    """
    Logs all requests with timing information.
    """
    # Start time
    start_time = time.time()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Log response
    logger.info(
        f"Response: {request.method} {request.url.path} "
        f"status={response.status_code} duration={duration:.3f}s"
    )
    
    # Add custom header
    response.headers["X-Process-Time"] = str(duration)
    
    return response
```

**Log Output Example:**

```
2026-02-09 10:30:45 | INFO | Request: POST /api/v1/resume/upload
2026-02-09 10:30:45 | INFO | File saved: ./uploads/abc123.pdf (1234567 bytes)
2026-02-09 10:30:46 | INFO | OCR extraction started
2026-02-09 10:30:47 | INFO | Extracted 3456 characters from PDF
2026-02-09 10:30:47 | INFO | ResumeParser initialized with: groq
2026-02-09 10:30:47 | INFO | LLM parsing started
2026-02-09 10:30:49 | INFO | Resume parsed successfully
2026-02-09 10:30:49 | INFO | Resume 123 processed successfully
2026-02-09 10:30:49 | INFO | Response: POST /api/v1/resume/upload status=200 duration=4.123s
```

---

## 🚀 Deployment Architecture

### AWS Infrastructure

```
┌──────────────────────────────────────────────────────────┐
│                    Route 53 (DNS)                        │
│  ┌────────────────────┐    ┌────────────────────────┐   │
│  │ resume.dinesh      │    │ api.dinesh             │   │
│  │ suthar.com         │    │ suthar.com             │   │
│  └──────────┬─────────┘    └──────────┬─────────────┘   │
└─────────────┼────────────────────────┼──────────────────┘
              │                        │
              │                        │
┌─────────────▼────────────────────────▼──────────────────┐
│           Application Load Balancer (ALB)               │
│  • SSL/TLS termination (ACM certificate)                │
│  • Health checks on /health endpoint                    │
│  • Target group routing                                 │
└─────────────┬────────────────────────┬──────────────────┘
              │                        │
┌─────────────▼──────────┐   ┌────────▼───────────────────┐
│   ECS Service          │   │   ECS Service              │
│   (Frontend)           │   │   (Backend)                │
│                        │   │                            │
│  ┌──────────────────┐ │   │  ┌──────────────────────┐ │
│  │  Fargate Task    │ │   │  │  Fargate Task        │ │
│  │  (Container)     │ │   │  │  (Container)         │ │
│  │                  │ │   │  │                      │ │
│  │  • nginx         │ │   │  │  • Python/FastAPI    │ │
│  │  • React build   │ │   │  │  • Tesseract OCR     │ │
│  │  • Port 80       │ │   │  │  • Port 8000         │ │
│  └──────────────────┘ │   │  └──────┬───────────────┘ │
│                        │   │         │                  │
│  Auto-scaling:         │   │  Auto-scaling:             │
│  Min: 1, Max: 3        │   │  Min: 1, Max: 5            │
└────────────────────────┘   └─────────┼──────────────────┘
                                       │
                          ┌────────────▼─────────────────┐
                          │  AWS Secrets Manager         │
                          │  • SECRET_KEY                │
                          │  • Database credentials      │
                          │  (LLM keys in DB, encrypted) │
                          └──────────────────────────────┘
                                       │
                          ┌────────────▼─────────────────┐
                          │  EFS (Elastic File System)   │
                          │  • Uploads directory         │
                          │  • Database file (SQLite)    │
                          │  • Logs                      │
                          └──────────────────────────────┘
```

### Docker Configuration

#### Backend Dockerfile

```dockerfile
# File: backend/Dockerfile

# Multi-stage build for smaller image

# Stage 1: Build stage (with build tools)
FROM python:3.11-slim as builder

# Install system dependencies for building
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    tesseract-ocr \
    libtesseract-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime stage (minimal)
FROM python:3.11-slim

# Install only runtime dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /root/.local /root/.local

# Set Python path
ENV PATH=/root/.local/bin:$PATH

# Create app directory
WORKDIR /app

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs uploads

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/api/v1/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Dockerfile Best Practices:**
- **Multi-stage build:** Reduces final image size
- **Layer caching:** Dependencies installed before code copy
- **Non-root user:** (Can be added for extra security)
- **Health check:** AWS ECS can monitor container health

#### Frontend Dockerfile

```dockerfile
# File: frontend/Dockerfile

# Multi-stage build

# Stage 1: Build React application
FROM node:18-alpine as builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy source code
COPY . .

# Build for production
RUN npm run build

# Stage 2: Serve with nginx
FROM nginx:alpine

# Copy built assets from builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# nginx starts automatically
CMD ["nginx", "-g", "daemon off;"]
```

**Frontend nginx.conf:**

```nginx
# File: frontend/nginx.conf

server {
    listen 80;
    server_name _;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml text/javascript;
    
    # SPA routing (all routes to index.html)
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Cache static assets
    location /assets {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Security headers
    add_header X-Frame-Options "DENY";
    add_header X-Content-Type-Options "nosniff";
    add_header X-XSS-Protection "1; mode=block";
}
```

### Docker Compose (Local Development)

```yaml
# File: docker-compose.yml

version: '3.8'

services:
  # Backend API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: resume-reader-backend
    ports:
      - "8000:8000"
    environment:
      - ENV=development
      - DEBUG=True
      - DATABASE_URL=sqlite:///./resume_reader.db
      - SECRET_KEY=dev-secret-key-change-this-in-production
      - BACKEND_URL=http://localhost:8000
      - FRONTEND_URL=http://localhost:3000
    volumes:
      - ./backend:/app              # Live code reload
      - backend_logs:/app/logs      # Persist logs
      - backend_uploads:/app/uploads # Persist uploads
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:8000/api/v1/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s

  # Frontend React App
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: resume-reader-frontend
    ports:
      - "3000:80"
    environment:
      - VITE_API_URL=http://localhost:8000/api/v1
    depends_on:
      - backend
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost/"]
      interval: 30s
      timeout: 3s
      retries: 3

volumes:
  backend_logs:
  backend_uploads:
```

### AWS ECS Task Definitions

#### Backend Task Definition

```json
{
  "family": "resume-reader-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "<AWS_ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com/resume-reader-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENV",
          "value": "production"
        },
        {
          "name": "DEBUG",
          "value": "False"
        },
        {
          "name": "BACKEND_URL",
          "value": "https://api.dineshsuthar.com"
        },
        {
          "name": "FRONTEND_URL",
          "value": "https://resume.dineshsuthar.com"
        }
      ],
      "secrets": [
        {
          "name": "SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:resume-reader/secret-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/resume-reader-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": [
          "CMD-SHELL",
          "python -c 'import requests; requests.get(\"http://localhost:8000/api/v1/health\")' || exit 1"
        ],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      },
      "mountPoints": [
        {
          "sourceVolume": "uploads",
          "containerPath": "/app/uploads"
        },
        {
          "sourceVolume": "logs",
          "containerPath": "/app/logs"
        }
      ]
    }
  ],
  "volumes": [
    {
      "name": "uploads",
      "efsVolumeConfiguration": {
        "fileSystemId": "fs-xxxxxxxxx",
        "transitEncryption": "ENABLED"
      }
    },
    {
      "name": "logs",
      "efsVolumeConfiguration": {
        "fileSystemId": "fs-xxxxxxxxx",
        "transitEncryption": "ENABLED"
      }
    }
  ],
  "executionRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskRole"
}
```

### Deployment Scripts

#### Backend Deployment

```bash
#!/bin/bash
# File: deployment/scripts/deploy-backend.sh

set -e  # Exit on error

echo "🚀 Deploying Resume Reader Backend to AWS ECS"

# Configuration
AWS_REGION="us-east-1"
ECR_REPO="resume-reader-backend"
ECS_CLUSTER="resume-reader-cluster"
ECS_SERVICE="backend-service"
TASK_DEFINITION="resume-reader-backend"

# Get AWS account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO}"

echo "📦 Building Docker image..."
cd ../../backend
docker build -t ${ECR_REPO}:latest .

echo "🔑 Logging into ECR..."
aws ecr get-login-password --region ${AWS_REGION} | \
    docker login --username AWS --password-stdin ${ECR_URI}

echo "🏷️  Tagging image..."
docker tag ${ECR_REPO}:latest ${ECR_URI}:latest
docker tag ${ECR_REPO}:latest ${ECR_URI}:$(git rev-parse --short HEAD)

echo "⬆️  Pushing to ECR..."
docker push ${ECR_URI}:latest
docker push ${ECR_URI}:$(git rev-parse --short HEAD)

echo "🔄 Updating ECS service..."
aws ecs update-service \
    --cluster ${ECS_CLUSTER} \
    --service ${ECS_SERVICE} \
    --force-new-deployment \
    --region ${AWS_REGION}

echo "⏳ Waiting for deployment to complete..."
aws ecs wait services-stable \
    --cluster ${ECS_CLUSTER} \
    --services ${ECS_SERVICE} \
    --region ${AWS_REGION}

echo "✅ Backend deployment complete!"
```

### Domain Configuration (Nginx)

**Production Reverse Proxy:**

```nginx
# File: nginx/nginx.conf

# Backend API
server {
    listen 443 ssl http2;
    server_name api.dineshsuthar.com;
    
    # SSL certificate (from Let's Encrypt or ACM)
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    
    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    
    # Proxy to backend
    location / {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for long-running requests (OCR/LLM)
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
    
    # Health check endpoint
    location /health {
        proxy_pass http://backend:8000/api/v1/health;
        access_log off;
    }
}

# Frontend
server {
    listen 443 ssl http2;
    server_name resume.dineshsuthar.com;
    
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Proxy to frontend
    location / {
        proxy_pass http://frontend:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# HTTP to HTTPS redirect
server {
    listen 80;
    server_name api.dineshsuthar.com resume.dineshsuthar.com;
    return 301 https://$server_name$request_uri;
}
```

---

## 📚 API Endpoints Reference

### Authentication Endpoints

#### POST /api/v1/auth/register
Register a new user account.

**Request:**
```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "SecurePassword123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "is_active": false,
  "is_admin": false,
  "created_at": "202 6-02-09T10:30:00Z"
}
```

**Errors:**
- `400`: Email/username already exists
- `422`: Validation error (invalid email, weak password)

---

#### POST /api/v1/auth/login
Login and receive JWT token.

**Request (Form Data):**
```
username=johndoe
password=SecurePassword123
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors:**
- `401`: Invalid credentials
- `403`: Account not activated by admin

---

#### GET /api/v1/auth/me
Get current user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "is_active": true,
  "is_admin": false,
  "created_at": "2026-02-09T10:30:00Z"
}
```

**Errors:**
- `401`: Invalid or expired token

---

### Resume Endpoints

#### POST /api/v1/resume/upload
Upload and process a resume.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Request:**
```
file: <resume.pdf or image file>
```

**Response (200):**
```json
{
  "success": true,
  "message": "Resume processed successfully",
  "resume_id": 123,
  "data": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1-555-0123",
    "skills": ["Python", "React", "AWS"],
    "years_of_experience": "5 years",
    "education": ["BS Computer Science, MIT"],
    "current_job": "Senior Software Engineer",
    "companies": ["Google", "Microsoft"],
    "linkedin": "https://linkedin.com/in/johndoe",
    "certifications": ["AWS Certified Solutions Architect"],
    "location": "San Francisco, CA"
  }
}
```

**Errors:**
- `400`: Invalid file type or size
- `401`: Unauthorized
- `500`: Processing failed (OCR or LLM error)

---

#### GET /api/v1/resume/list
List all resumes for current user.

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
[
  {
    "id": 123,
    "filename": "john_doe_resume.pdf",
    "status": "completed",
    "created_at": "2026-02-09T10:30:00Z",
    "parsed_data": { ... }
  },
  {
    "id": 124,
    "filename": "resume_v2.pdf",
    "status": "processing",
    "created_at": "2026-02-09T11:00:00Z",
    "parsed_data": null
  }
]
```

---

#### GET /api/v1/resume/{id}
Get specific resume details.

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "id": 123,
  "filename": "john_doe_resume.pdf",
  "file_path": "/app/uploads/abc123.pdf",
  "extracted_text": "John Doe\nSenior Software Engineer...",
  "parsed_data": { ... },
  "status": "completed",
  "created_at": "2026-02-09T10:30:00Z",
  "updated_at": "2026-02-09T10:30:45Z"
}
```

**Errors:**
- `404`: Resume not found
- `403`: Not authorized to view this resume

---

### Admin Endpoints

#### GET /api/v1/admin/users
List all users (admin only).

**Headers:**
```
Authorization: Bearer <admin_token>
```

**Response (200):**
```json
[
  {
    "id": 1,
    "email": "user1@example.com",
    "username": "user1",
    "is_active": true,
    "is_admin": false,
    "created_at": "2026-02-09T10:00:00Z"
  },
  {
    "id": 2,
    "email": "user2@example.com",
    "username": "user2",
    "is_active": false,
    "is_admin": false,
    "created_at": "2026-02-09T10:15:00Z"
  }
]
```

**Errors:**
- `403`: Admin access required

---

#### PATCH /api/v1/admin/users/{id}/activate
Activate a user account (admin only).

**Headers:**
```
Authorization: Bearer <admin_token>
```

**Response (200):**
```json
{
  "id": 2,
  "email": "user2@example.com",
  "username": "user2",
  "is_active": true,
  "is_admin": false
}
```

---

#### PATCH /api/v1/admin/users/{id}/deactivate
Deactivate a user account (admin only).

**Headers:**
```
Authorization: Bearer <admin_token>
```

**Response (200):**
```json
{
  "id": 2,
  "email": "user2@example.com",
  "username": "user2",
  "is_active": false,
  "is_admin": false
}
```

---

### Settings Endpoints

#### GET /api/v1/admin/settings
Get system settings (admin only).

**Headers:**
```
Authorization: Bearer <admin_token>
```

**Response (200):**
```json
{
  "active_llm_provider": "groq",
  "groq_api_key": "***masked***",
  "gemini_api_key": "***masked***",
  "openai_api_key": ""
}
```

---

#### POST /api/v1/admin/settings
Update system settings (admin only).

**Headers:**
```
Authorization: Bearer <admin_token>
Content-Type: application/json
```

**Request:**
```json
{
  "active_llm_provider": "groq",
  "groq_api_key": "gsk_new_key_here",
  "gemini_api_key": "",
  "openai_api_key": ""
}
```

**Response (200):**
```json
{
  "message": "Settings updated successfully"
}
```

**Notes:**
- Empty string for API key = don't update that key
- Keys are encrypted before storage
- Changes take effect immediately

---

### Health Check Endpoint

#### GET /api/v1/health
Health check for monitoring.

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-09T10:30:00Z",
  "version": "1.0.0"
}
```

---

## 🏛️ Code Structure & Patterns

### Design Patterns Used

#### 1. Factory Pattern (LLM Service)

```python
# Dynamically creates provider instances
class LLMService:
    def __init__(self, provider: str, api_key: str):
        self.provider_map = {
            "groq": GroqProvider,
            "gemini": GeminiProvider,
            "openai": OpenAIProvider,
        }
        
        provider_class = self.provider_map[provider]
        self.provider = provider_class(api_key)
```

**Benefits:**
- Easy to add new providers
- Consistent interface
- Runtime provider selection

---

#### 2. Repository Pattern (CRUD Layer)

```python
# Abstracts database operations
# File: backend/app/crud/user.py

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def create_user(db: Session, user: UserCreate):
    # Business logic here
    pass
```

**Benefits:**
- Separates business logic from data access
- Easier to test
- Can swap database implementations

---

#### 3. Dependency Injection (FastAPI)

```python
# Database session injected into endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    return user_crud.get_all_users(db)
```

**Benefits:**
- Loose coupling
- Easier testing (can inject mocks)
- Automatic resource cleanup

---

#### 4. Strategy Pattern (OCR Service)

```python
# Different strategies for PDF vs image
class OCRService:
    @classmethod
    def extract_text(cls, file_path: str):
        ext = Path(file_path).suffix
        
        if ext == '.pdf':
            return cls.extract_from_pdf(file_path)
        else:
            return cls.extract_from_image(file_path)
```

**Benefits:**
- Flexible text extraction
- Easy to add new file types
- Encapsulated algorithms

---

#### 5. Middleware Pattern

```python
# Request/response interception
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Before request
    start = time.time()
    
    # Process request
    response = await call_next(request)
    
    # After request
    duration = time.time() - start
    logger.info(f"Request took {duration}s")
    
    return response
```

**Benefits:**
- Cross-cutting concerns (logging, auth)
- Reusable across endpoints
- Clean separation

---

### Project Structure Best Practices

**Backend Structure:**
```
backend/
├── app/
│   ├── api/v1/          # API routes (versioned)
│   ├── core/            # Core utilities (config, security)
│   ├── crud/            # Database operations
│   ├── db/              # Database connection
│   ├── middleware/      # Request/response middleware
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas (validation)
│   ├── services/        # Business logic
│   └── utils/           # Helper functions
├── tests/               # Tests (unit, integration, e2e)
├── logs/                # Application logs
├── uploads/             # Uploaded files
├── requirements.txt     # Dependencies
└── .env                 # Environment variables
```

**Key Principles:**
- **Separation of concerns:** Each module has single responsibility
- **Layered architecture:** API → Service → CRUD → Database
- **Dependency inversion:** High-level modules don't depend on low-level
- **DRY principle:** Reusable components

---

## ⚙️ Environment Configuration

### Backend Environment Variables

**.env.dev (Development):**
```bash
# Application
ENV=development
DEBUG=True
APP_NAME=AI Resume Reader

# Server
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000
API_V1_PREFIX=/api/v1

# Security
SECRET_KEY=dev-secret-key-generate-with-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL=sqlite:///./resume_reader.db

# File Upload
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_EXTENSIONS=.pdf,.png,.jpg,.jpeg
UPLOAD_DIR=./uploads

# Logging
LOG_LEVEL=DEBUG
LOG_DIR=./logs
```

**.env.prod (Production):**
```bash
# Application
ENV=production
DEBUG=False
APP_NAME=AI Resume Reader

# Server
BACKEND_URL=https://api.dineshsuthar.com
FRONTEND_URL=https://resume.dineshsuthar.com
API_V1_PREFIX=/api/v1

# Security (from AWS Secrets Manager)
SECRET_KEY=${SECRET_KEY}  # Injected from Secrets Manager
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database (on EFS)
DATABASE_URL=sqlite:////mnt/efs/resume_reader.db

# File Upload (on EFS)
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=.pdf,.png,.jpg,.jpeg
UPLOAD_DIR=/mnt/efs/uploads

# Logging (on EFS)
LOG_LEVEL=INFO
LOG_DIR=/mnt/efs/logs
```

### Frontend Environment Variables

**.env.development:**
```bash
VITE_API_URL=http://localhost:8000/api/v1
VITE_ENV=development
```

**.env.production:**
```bash
VITE_API_URL=https://api.dineshsuthar.com/api/v1
VITE_ENV=production
```

---

## 🧪 Testing & Debugging

### Manual Testing Workflow

**1. Test Authentication:**
```bash
# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","username":"testuser","password":"Test123"}'

# Login (get token)
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=testuser&password=Test123" | jq -r '.access_token')

# Get current user
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

**2. Test Resume Upload:**
```bash
# Upload resume
curl -X POST http://localhost:8000/api/v1/resume/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sample_resume.pdf"

# List resumes
curl http://localhost:8000/api/v1/resume/list \
  -H "Authorization: Bearer $TOKEN"
```

**3. Test Admin Functions (after making user admin in DB):**
```bash
# Get all users
curl http://localhost:8000/api/v1/admin/users \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# Activate user
curl -X PATCH http://localhost:8000/api/v1/admin/users/2/activate \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

### Debugging Tips

**1. Check Logs:**
```bash
# Real-time log viewing
tail -f backend/logs/app.log

# Filter errors only
tail -f backend/logs/errors.log

# Search for specific request
grep "Resume 123" backend/logs/app.log
```

**2. Database Inspection:**
```bash
# Open SQLite database
sqlite3 backend/resume_reader.db

# Check users
SELECT * FROM users;

# Check system settings
SELECT setting_key, setting_value FROM system_settings;
```

**3. Test OCR Independently:**
```python
# Python shell
from app.services.ocr_service import OCRService

ocr = OCRService()
text = ocr.extract_text("path/to/file.pdf")
print(f"Extracted {len(text)} characters")
print(text[:500])  # First 500 chars
```

**4. Test LLM Independently:**
```python
from app.services.llm_service import LLMService

llm = LLMService(provider="groq", api_key="gsk_...")
response = llm.generate("Test prompt: Say hello")
print(response)
```

---

## 🎯 Conclusion

This AI Resume Reader application represents a **production-grade, enterprise-ready** system with:

### Key Achievements

✅ **Dynamic Configuration** - Admin can switch LLM providers without restart  
✅ **Security First** - JWT auth, bcrypt hashing, Fernet encryption  
✅ **Scalable Architecture** - Microservices-ready, containerized  
✅ **Comprehensive Logging** - Full tracebacks with Loguru  
✅ **Error Handling** - Try-except blocks with meaningful errors  
✅ **Clean Code** - Design patterns, separation of concerns  
✅ **Deployment Ready** - Docker, AWS ECS, nginx configuration  
✅ **Admin Controls** - User management and system configuration  
✅ **Multi-Provider Support** - Groq, Gemini, OpenAI  
✅ **Hybrid OCR** - Handles both text and scanned PDFs  

### Technology Highlights

- **FastAPI** for high-performance API
- **React** for modern UI
- **SQLAlchemy** for database abstraction
- **Loguru** for advanced logging
- **Docker** for containerization
- **AWS ECS** for production deployment
- **Nginx** for reverse proxy
- **Pydantic** for validation
- **JWT** for stateless authentication

### Unique Features

1. **Database-driven LLM configuration** (game-changer!)
2. **Encrypted API key storage** (security)
3. **Hybrid OCR approach** (handles all PDF types)
4. **Factory pattern for LLM providers** (extensible)
5. **Admin approval workflow** (controlled access)

---

## 📞 Support & Maintenance

### Common Issues

**Issue:** Tesseract not found  
**Solution:** Install Tesseract OCR: `apt-get install tesseract-ocr`

**Issue:** Database locked error  
**Solution:** SQLite doesn't handle concurrent writes well. Consider PostgreSQL for production.

**Issue:** LLM parsing fails  
**Solution:** Check API key is correct and has quota remaining.

**Issue:** Frontend can't reach backend  
**Solution:** Check CORS configuration and API_URL environment variable.

---

## 🚀 Future Enhancements

- [ ] Add refresh tokens for extended sessions
- [ ] Implement rate limiting
- [ ] Add Redis for caching
- [ ] WebSocket for real-time updates
- [ ] Export resume data (PDF, JSON, CSV)
- [ ] Bulk resume processing
- [ ] Advanced analytics dashboard
- [ ] Integration tests suite
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Multi-language OCR support
- [ ] Resume comparison feature
- [ ] Email notifications

---

**Built with ❤️ using FastAPI, React, and Production Best Practices**

*For questions or issues, refer to the logs or contact the development team.*
