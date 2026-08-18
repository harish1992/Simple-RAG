
import requests
import ast
import os

from atlassian.confluence import Confluence
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_text_splitters import MarkdownTextSplitter
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.documents import Document
from markdownify import markdownify as md

# If you want to use a session, you can create it like this:
session =  requests.Session()
# and pass it to the Confluence constructor
load_dotenv()
URL = os.getenv('CONFLUENCE_URL')
USER = os.getenv('USER_NAME')
API_TOKEN = os.getenv('API_TOKEN')
confluence = Confluence(
    url=URL,
    username=USER,
    password=API_TOKEN,
    cloud=True,)
TITLE = os.getenv('TITLE')
SPACE = os.getenv('SPACE')

LANGUAGE_MAP = {'py': 'python',
                'groovy': 'groovy',
                'none': ''}

def get_markdown_from_confluence() -> []:
    md_files = []
    if(confluence.page_exists(SPACE, TITLE, None)):
	    page_id = confluence.get_page_id(SPACE, TITLE)
	    page = confluence.scrap_regex_from_page(page_id, regex=".*")
	    soup = BeautifulSoup('\n'.join(page),"html.parser")
	    for strm in reversed(soup.find_all("ac:structured-macro")):
		    lang_str_raw = strm.find("ac:parameter")
		    lang = 'none'
		    if(lang_str_raw is not None and lang_str_raw.get("ac:name") == "language"):
		    	lang_str = lang_str_raw.get_text()
		    	lang = LANGUAGE_MAP[lang_str]
		    if(strm.get("ac:name") == "code"):
			    code_raw = strm.find("ac:plain-text-body")
			    pre = soup.new_tag('pre'); code = soup.new_tag('code')
			    code['class'] = [f'language-{lang}']
			    code.string = code_raw.get_text() if code_raw else ''
			    pre.append(code)
			    strm.replace_with(pre)

	    md_content = md(str(soup), heading_style='ATX')
	    print(md_content)
	    md_files.append(md_content)
    return md_files

## split the documents
def text_splitting():
    chunks = []
    markdown_splitter = MarkdownTextSplitter(chunk_size=500, chunk_overlap=50)
    markdown_files = get_markdown_from_confluence()
    for md_file in markdown_files:
        texts = markdown_splitter.create_documents([md_file])
        chunks.append(texts)
    return chunks

## store data in vector store and Retrieve data
def store_and_retrieve():
    chunks = text_splitting()
    documents = [document
            for group in chunks
            for document in group]
    embeddings = OllamaEmbeddings(model = "nomic-embed-text")
    vector_store = Chroma(collection_name="test_collection", embedding_function=embeddings)
    ids = vector_store.add_documents(documents)
    #llama model with 3b parameters
    retriever = vector_store.as_retriever()
    return retriever

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


prompt_template = """Use the context provided to answer 
the user's question below. If you do not know the answer 
based on the context provided, tell the user that you do 
not know the answer to their question based on the context
provided and that you are sorry.

context: {context}

question: {query}

answer: """


llm = OllamaLLM(model="llama3.2:3b")
custom_rag_prompt = PromptTemplate.from_template(prompt_template)
retriever = store_and_retrieve()
rag_chain = (
    {"context": retriever | format_docs, "query": RunnablePassthrough()}
    | custom_rag_prompt
    | llm
    | StrOutputParser()
)

print(rag_chain.invoke(
  "pick some groovy examples"
))


