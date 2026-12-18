package com.practice.strings;

public class CheckRotation
{
    public static void main(String[] args)
    {
       String s1 = "abcd";
       String s2 = "dabc";
       
       String s3 = s1 + s1;
       
       if(s3.contains(s2))
       {
           System.out.println("s2 is right rotated of s1");
       }
       
        }
}