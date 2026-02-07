import os
import re
import fitz  # PyMuPDF
from PIL import Image
from pdf2docx import Converter
from docx2pdf import convert as docx_to_pdf_conv
from rembg import remove
import io


def _sanitize_filename(name: str) -> str:
    name = re.sub(r"[\\/:*?\"<>|]+", "_", name)
    name = name.strip().strip(".")
    return name or "output"


class FileProcessor:
    @staticmethod
    def pdf_to_images(pdf_path, output_folder, fmt="png", dpi=300, quality=95):
        """แปลงแต่ละหน้าของ PDF เป็นรูปภาพ พร้อมกำหนด DPI และคุณภาพ"""
        doc = fitz.open(pdf_path)
        os.makedirs(output_folder, exist_ok=True)
        paths = []
        # คำนวณ zoom จาก DPI (72 คือ DPI มาตรฐานของ PDF)
        zoom = dpi / 72
        mat = fitz.Matrix(zoom, zoom)
        
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=mat)
            img_path = os.path.join(output_folder, f"page_{i+1}.{fmt}")
            if fmt.lower() in ["jpg", "jpeg"]:
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.save(img_path, "JPEG", quality=quality)
            else:
                pix.save(img_path)
            paths.append(img_path)
        doc.close()
        return paths

    @staticmethod
    def images_to_pdf(image_paths, output_pdf_path):
        """รวมรูปภาพหลายไฟล์เป็น PDF เดียว"""
        doc = fitz.open()
        for img_path in image_paths:
            try:
                img = Image.open(img_path)
                # แปลงเป็น RGB เพื่อรองรับ PDF
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='JPEG', quality=90)
                
                img_pdf = fitz.open("pdf", img_byte_arr.getvalue())
                doc.insert_pdf(img_pdf)
            except Exception as e:
                print(f"Error processing image {img_path}: {e}")
        doc.save(output_pdf_path)
        doc.close()

    @staticmethod
    def convert_image(input_path, output_path, target_format, quality=95):
        """แปลงฟอร์แมตรูปภาพ พร้อมกำหนดคุณภาพ"""
        with Image.open(input_path) as img:
            target_format = target_format.upper()
            if target_format in ["JPG", "JPEG"]:
                img = img.convert("RGB")
                img.save(output_path, "JPEG", quality=quality)
            else:
                img.save(output_path, target_format)

    @staticmethod
    def remove_background(input_path, output_path):
        """ลบพื้นหลังรูปภาพ (ทำงานแบบออฟไลน์)"""
        with open(input_path, 'rb') as i:
            input_data = i.read()
            output_data = remove(input_data)
            with open(output_path, 'wb') as o:
                o.write(output_data)

    @staticmethod
    def pdf_to_word(pdf_path, docx_path):
        """แปลง PDF เป็น Word (Offline)"""
        cv = Converter(pdf_path)
        cv.convert(docx_path, start=0, end=None)
        cv.close()

    @staticmethod
    def word_to_pdf(docx_path, pdf_path):
        """แปลง Word เป็น PDF (ต้องมี MS Word ติดตั้งในเครื่องสำหรับ docx2pdf)"""
        docx_to_pdf_conv(docx_path, pdf_path)

    @staticmethod
    def protect_pdf(input_path, output_path, password):
        """ใส่รหัสผ่านให้ PDF"""
        doc = fitz.open(input_path)
        doc.save(
            output_path, 
            encryption=fitz.PDF_ENCRYPT_AES_256, 
            owner_pw=password, 
            user_pw=password
        )
        doc.close()

    @staticmethod
    def unlock_pdf(input_path, output_path, password):
        """ถอดรหัสผ่าน PDF (ต้องรู้รหัสผ่านเดิม)"""
        doc = fitz.open(input_path)
        if doc.authenticate(password):
            doc.save(output_path)
            doc.close()
            return True
        doc.close()
        return False

    @staticmethod
    def merge_pdfs(pdf_paths, output_path):
        """รวมไฟล์ PDF หลายไฟล์เข้าด้วยกัน"""
        result = fitz.open()
        for pdf in pdf_paths:
            with fitz.open(pdf) as m_pdf:
                result.insert_pdf(m_pdf)
        result.save(output_path)
        result.close()

    @staticmethod
    def split_pdf(pdf_path, output_folder):
        """แยกหน้า PDF ทุกหน้าออกเป็นไฟล์ละหน้า"""
        os.makedirs(output_folder, exist_ok=True)
        with fitz.open(pdf_path) as doc:
            base_name = os.path.splitext(os.path.basename(pdf_path))[0]
            for i in range(len(doc)):
                new_pdf = fitz.open()
                new_pdf.insert_pdf(doc, from_page=i, to_page=i)
                new_pdf.save(os.path.join(output_folder, f"{base_name}_page_{i+1}.pdf"))
                new_pdf.close()
