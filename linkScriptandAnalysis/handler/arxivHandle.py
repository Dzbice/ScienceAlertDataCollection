from .doiHandle import download_pdf



def handler(paper_id, dest):
   url = f"https://arxiv.org/pdf/{paper_id}"
   result = download_pdf(url,dest)
   result["pdf_url"] = url
   return result