from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from io import BytesIO
from datetime import datetime

def generate_invoice_pdf(order):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        alignment=TA_CENTER,
        spaceAfter=30
    )
    
    elements.append(Paragraph("MOBIKART", title_style))
    elements.append(Paragraph("TAX INVOICE", styles['Heading2']))
    elements.append(Spacer(1, 20))
    
    # Order details
    order_data = [
        ['Order Number:', order.order_number, 'Order Date:', order.created_at.strftime('%Y-%m-%d')],
        ['Payment ID:', order.payment_id, 'Status:', order.get_status_display()],
    ]
    
    order_table = Table(order_data, colWidths=[2*inch, 2*inch, 1.5*inch, 1.5*inch])
    order_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
    ]))
    
    elements.append(order_table)
    elements.append(Spacer(1, 20))
    
    # Billing details
    elements.append(Paragraph("Billing Information", styles['Heading3']))
    billing_data = [
        ['Name:', order.full_name],
        ['Email:', order.email],
        ['Phone:', order.phone],
        ['Address:', order.address],
        ['City:', f"{order.city}, {order.state} - {order.pincode}"],
    ]
    
    billing_table = Table(billing_data, colWidths=[1.5*inch, 5*inch])
    billing_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
    ]))
    
    elements.append(billing_table)
    elements.append(Spacer(1, 20))
    
    # Items table
    elements.append(Paragraph("Order Items", styles['Heading3']))
    
    item_data = [['Product', 'Quantity', 'Price', 'Subtotal']]
    
    for item in order.items.all():
        item_data.append([
            item.product.name,
            str(item.quantity),
            f"₹{item.price}",
            f"₹{item.subtotal}"
        ])
    
    item_data.append(['', '', 'Total:', f"₹{order.total_amount}"])
    
    item_table = Table(item_data, colWidths=[3.5*inch, 1*inch, 1.5*inch, 1.5*inch])
    item_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -2), 1, colors.black),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ECF0F1')),
    ]))
    
    elements.append(item_table)
    elements.append(Spacer(1, 30))
    
    # Footer
    footer_text = "Thank you for shopping with MOBIKART!"
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf