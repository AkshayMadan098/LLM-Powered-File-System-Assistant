import os
import datetime
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_directory():
    os.makedirs("resumes", exist_ok=True)
    print("Created 'resumes' directory.")

def generate_txt():
    content = """Bob Jones
Email: bob.jones@email.com | Phone: 555-0344 | GitHub: github.com/bobjones

PROFESSIONAL SUMMARY
Dedicated backend developer with over 5 years of deep experience in building enterprise Java applications, database optimization, and container orchestration. Familiar with Python for scripting and automation.

SKILLS
- Languages: Java, Python (Intermediate), SQL
- Frameworks & Libraries: Spring Boot, Spring Cloud, Hibernate
- Databases: MySQL, PostgreSQL, Redis
- DevOps & Tools: Kubernetes, Docker, Jenkins CI/CD, Git, Linux

EXPERIENCE
Backend Developer | SystemSystems | 2021 - Present
- Designed and maintained high-throughput REST APIs using Spring Boot, servicing over 50,000 daily active users.
- Migrated legacy monolithic systems to a microservices architecture using Spring Cloud and Docker, improving system reliability by 25%.
- Implemented CI/CD pipelines using Jenkins, reducing deployment errors and pipeline runtime by 40%.
- Used Python scripts to automate database backups, schema migrations, and log monitoring tasks.

Software Engineer | DevGroup | 2019 - 2021
- Developed and optimized database schemas in PostgreSQL, resulting in a 15% reduction in query latency.
- Collaborated with frontend teams to integrate user-facing elements with server-side logic.
- Maintained unit and integration test coverage above 85% using JUnit and Mockito.

EDUCATION
Bachelor of Science in Computer Science | State University | 2015 - 2019
"""
    filepath = os.path.join("resumes", "resume_bob_jones.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated TXT resume: {filepath}")

def generate_docx():
    doc = Document()
    doc.add_heading('Jane Smith', 0)
    doc.add_paragraph('Email: jane.smith@email.com | Phone: 555-0233 | Portfolio: janesmith.dev')
    
    doc.add_heading('Professional Summary', level=1)
    doc.add_paragraph(
        "Creative and detail-oriented Full Stack Developer with over 6 years of expertise in building modern, "
        "responsive web applications. Passionate about performance, clean code, and writing robust JavaScript/TypeScript codebases."
    )
    
    doc.add_heading('Skills', level=1)
    doc.add_paragraph("• Languages: JavaScript, TypeScript, HTML5, CSS3, SQL")
    doc.add_paragraph("• Frontend Frameworks: React, Next.js, Redux Toolkit, TailwindCSS")
    doc.add_paragraph("• Backend Frameworks: Node.js, Express, NestJS")
    doc.add_paragraph("• Databases & Infrastructure: MongoDB, PostgreSQL, AWS (S3, EC2), Git")
    
    doc.add_heading('Professional Experience', level=1)
    
    doc.add_heading('Full Stack Engineer | WebBuilders | 2022 - Present', level=2)
    doc.add_paragraph(
        "- Built and shipped a responsive e-commerce web application using Next.js, TailwindCSS, and Node.js, increasing checkout conversions by 18%.\n"
        "- Designed and implemented robust REST APIs using Express.js and integrated them with MongoDB databases.\n"
        "- Supervised a team of 3 junior frontend developers, conducting code reviews and mentoring them on modern React state management patterns."
    )
    
    doc.add_heading('Frontend Developer | CreativeApp | 2020 - 2022', level=2)
    doc.add_paragraph(
        "- Developed reusable and highly interactive frontend components in React, lowering load times by 30%.\n"
        "- Integrated RESTful APIs and WebSockets to enable real-time dashboard updates and messaging modules.\n"
        "- Formulated automated test suites using Jest and React Testing Library to achieve 90% test coverage."
    )
    
    doc.add_heading('Education', level=1)
    doc.add_paragraph("Bachelor of Science in Software Engineering | Tech Institute | 2016 - 2020")
    
    filepath = os.path.join("resumes", "resume_jane_smith.docx")
    doc.save(filepath)
    print(f"Generated DOCX resume: {filepath}")

def generate_pdf():
    filepath = os.path.join("resumes", "resume_john_doe.pdf")
    
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    
    # Simple formatting helpers
    y = height - 50
    
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, y, "John Doe")
    y -= 25
    
    c.setFont("Helvetica", 10)
    c.drawString(50, y, "Email: john.doe@email.com | Phone: 555-0199 | Location: San Francisco, CA")
    y -= 15
    c.line(50, y, width - 50, y)
    y -= 25
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Professional Summary")
    y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(50, y, "Experienced Backend Engineer specializing in Python web services, cloud infrastructure (AWS),")
    y -= 12
    c.drawString(50, y, "and microservices orchestration. Adept at driving software engineering best practices, optimizing")
    y -= 12
    c.drawString(50, y, "database performance, and leading feature development in fast-paced startup environments.")
    y -= 25
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Skills")
    y -= 15
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "• Programming Languages:")
    c.setFont("Helvetica", 10)
    c.drawString(180, y, "Python, SQL, Bash")
    y -= 12
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "• Web Frameworks:")
    c.setFont("Helvetica", 10)
    c.drawString(180, y, "Django, FastAPI, Flask, REST APIs")
    y -= 12
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "• DevOps & Cloud:")
    c.setFont("Helvetica", 10)
    c.drawString(180, y, "AWS (S3, RDS, Lambda), Docker, Git, CI/CD Pipelines")
    y -= 12
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "• Databases:")
    c.setFont("Helvetica", 10)
    c.drawString(180, y, "PostgreSQL, MySQL, Redis")
    y -= 25
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Professional Experience")
    y -= 15
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Senior Software Engineer | TechCorp | 2023 - Present")
    y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(60, y, "- Designed and developed highly scalable RESTful microservices using Python and Django.")
    y -= 12
    c.drawString(60, y, "- Managed AWS deployments, implementing secure storage and database replication on RDS and S3.")
    y -= 12
    c.drawString(60, y, "- Pioneered backend integration of automated CI/CD workflows, shortening release cycles by 50%.")
    y -= 20
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Software Developer | SoftSolutions | 2021 - 2023")
    y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(60, y, "- Engineered backend services in Python and Flask, improving API endpoint response times by 35%.")
    y -= 12
    c.drawString(60, y, "- Implemented robust SQL queries and schema design in PostgreSQL, optimizing data retrieval processes.")
    y -= 12
    c.drawString(60, y, "- Collaborated closely with product managers to deliver 10+ core product features ahead of schedule.")
    y -= 25
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Education")
    y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(50, y, "Bachelor of Science in Computer Engineering | University of California, Berkeley | 2017 - 2021")
    
    c.showPage()
    c.save()
    print(f"Generated PDF resume: {filepath}")

if __name__ == "__main__":
    create_directory()
    generate_txt()
    generate_docx()
    try:
        generate_pdf()
    except Exception as e:
        print(f"Could not generate PDF. Ensure reportlab is installed. Error: {e}")
