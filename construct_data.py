from datamule import Portfolio
from PIL import Image, ImageFile
import numpy as np
from io import BytesIO
import csv


# Allow PIL to load truncated/incomplete images
ImageFile.LOAD_TRUNCATED_IMAGES = True

def analyze_image_colors(image_bytes):
    try:
        bio = BytesIO(image_bytes)
        img = Image.open(bio)
        img = img.convert('RGB')
        img_array = np.array(img)
        
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]

        
        # Count dominant colors
        green_mask = (g > r) & (g > b)
        red_mask = (r > g) & (r > b)
        blue_mask = (b > r) & (b > g)
        
        green_count = np.sum(green_mask)
        red_count = np.sum(red_mask)
        blue_count = np.sum(blue_mask)
        
        return {
            'green_pixels': green_count,
            'red_pixels': red_count,
            'blue_pixels': blue_count,
        }
    except Exception:
        return None

sic_codes = ['3711', '2911', '4911', '1311', '2621', '7372', '6211', '5912', '2834']
sic_names = {
    '3711': 'Automobiles',
    '2911': 'Petroleum Refining',
    '4911': 'Electric',
    '1311': 'Oil & Gas Extraction',
    '2621': 'Paper',
    '7372': 'Software',
    '6211': 'Finance',
    '5912': 'Retail',
    '2834': 'Pharma'
}

color_data_list = []

for sic in sic_codes:
    print(f"\nProcessing SIC {sic} - {sic_names[sic]}")
    
    portfolio = Portfolio(f'greenwashing_{sic}')
    portfolio.download_submissions(submission_type=['10-K', '10-Q'], document_type='GRAPHIC', sic=sic)
    
    count = 0
    for sub in portfolio:
        if count % 100 == 0:
            print(f"  {count} submissions")
        count += 1
        filing_date = sub.filing_date
        accession = sub.accession
        
        for doc in sub:
            if doc.type == "GRAPHIC":
                color_data = analyze_image_colors(doc.content)
                if color_data:
                    color_data_list.append({
                        'sic': sic,
                        'industry': sic_names[sic],
                        'accession': accession,
                        'filename': doc.path.split('/')[-1],
                        'filing_date': filing_date,
                        **color_data
                    })

# Sort by filing_date
color_data_list.sort(key=lambda x: x['filing_date'])

# Write to CSV
fieldnames = ['sic', 'industry', 'accession', 'filename', 'filing_date',
              'green_pixels', 'red_pixels', 'blue_pixels']

with open('image_color_analysis_multi_sic.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(color_data_list)

print(f"\nTotal records: {len(color_data_list)}")