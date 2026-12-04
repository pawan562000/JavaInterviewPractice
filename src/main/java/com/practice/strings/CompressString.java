package com.practice.strings;

import java.util.*;
public class CompressString {
    public static void main(String args[]) {
        
        String s = "javaProgramming";
      StringBuffer sb = new StringBuffer();
      
      HashMap<Character,Integer> map = new HashMap<>();
      
      for(int i=0;i<s.length();i++)
      {
          char c = s.charAt(i);
          Integer n = map.get(c);
          if(map.containsKey(c))
          {
              map.put(c,++n);
          }
          else
          {
              map.put(c,1);
          }
      }
      System.out.println(map);
      for(Map.Entry<Character,Integer> entry : map.entrySet())
      {
          sb.append(entry.getKey());
          sb.append(entry.getValue());
      }
      
    //   sb.append("pawan");
    //   sb.append("raj");
      System.out.println(sb);
      
      
    }
}