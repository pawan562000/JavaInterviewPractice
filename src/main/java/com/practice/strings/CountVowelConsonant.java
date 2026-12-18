package com.practice.strings;

public class CountVowelConsonant
{
    public static void main(String[] args)
    {
        String str = "welcome to java";
        int vCount=0;
        int cCount=0;
        
        for(int i=0;i<str.length();i++)
        {
            char cn = str.charAt(i);
            if(cn=='a' || cn=='e' || cn=='i' || cn =='o' || cn == 'u')
            {
                vCount++;
            }
            else
            {
                cCount++;
            }
        }
        System.out.println(vCount +" "+cCount);
    }
}