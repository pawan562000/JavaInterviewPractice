package com.practice.strings;

public class PalindromeCheck {
    public static void main(String args[]) {
     
     String ss="nawan";
    String rev= "";
    
   for(int i=ss.length()-1;i>=0;i--)
   {
       rev+=ss.charAt(i);
   }

if(ss.equals(rev))
{
     System.out.println("Palindrom");
}
else
{
    System.out.println(" Not Palindrom");
}
}
    }