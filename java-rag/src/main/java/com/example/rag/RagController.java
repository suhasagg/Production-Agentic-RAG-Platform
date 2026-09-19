package com.example.rag;

import java.util.*;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.client.advisor.vectorstore.QuestionAnswerAdvisor;
import org.springframework.ai.document.Document;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/rag")
public class RagController {
 private final VectorStore vectorStore;
 private final ChatClient chat;

 public RagController(VectorStore vectorStore, ChatClient.Builder builder) {
  this.vectorStore = vectorStore;
  this.chat = builder.defaultSystem(
    "Answer only from retrieved enterprise context. If context is insufficient, say so. Do not invent enterprise facts."
  ).build();
 }

 public record Doc(String id,String title,String text,Map<String,Object> metadata){}
 public record Ingest(List<Doc> documents){}
 public record Query(String question){}
 public record Answer(String answer){}

 @PostMapping("/documents")
 public Map<String,Object> ingest(@RequestBody Ingest req,@RequestHeader("X-Tenant-Id") String tenant){
  List<Document> docs=req.documents().stream().map(d -> {
   Map<String,Object> m=new HashMap<>(d.metadata()==null?Map.of():d.metadata());
   m.put("tenant_id",tenant); m.put("document_id",d.id()); m.put("title",d.title());
   return new Document(d.text(),m);
  }).toList();
  vectorStore.add(docs);
  return Map.of("ingested",docs.size());
 }

 @PostMapping("/query")
 public Answer query(@RequestBody Query q,@RequestHeader("X-Tenant-Id") String tenant){
  String safeTenant=tenant.replace("'","''");
  var advisor=QuestionAnswerAdvisor.builder(vectorStore).build();
  String content=chat.prompt()
    .advisors(advisor)
    .advisors(a -> a.param(QuestionAnswerAdvisor.FILTER_EXPRESSION,"tenant_id == '"+safeTenant+"'"))
    .user(q.question()).call().content();
  return new Answer(content);
 }
}