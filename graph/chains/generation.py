from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-5.6-terra",
    temperature=0,
    model_kwargs={"reasoning_effort": "none"}
)

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Answer the question using the context below. If the context does not "
            "contain enough information, say what is missing and use the provided "
            "context carefully. Keep the answer clear and concise.\n\n"
            "Context:\n{context}",
        ),
        ("human", "{question}"),
    ]
)

generation_chain = prompt | llm | StrOutputParser()
