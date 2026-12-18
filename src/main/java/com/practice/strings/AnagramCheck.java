package com.practice.strings;

import java.util.*;
public class AnagramCheck {
    public static void main(String args[]) {
     String s1 = "java";
     String s2 = "avja";
     
      if(s1.length()!=s2.length())
      {
           System.out.println(" not anagram");
      }
     
     char a1[]=s1.toCharArray();
     char a2[]=s2.toCharArray();
    
     
     Arrays.sort(a1);
     Arrays.sort(a2);
     
    if(Arrays.equals(a1,a2))
    {
      System.out.println("anagram");
    } 
    else
    {
         System.out.println(" not anagram");
    }
        }
}