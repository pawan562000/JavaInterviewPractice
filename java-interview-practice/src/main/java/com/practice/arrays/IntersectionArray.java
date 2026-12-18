package com.practice.arrays;

import java.util.*;
public class IntersectionArray
{
    public static void main(String[] args)
   {
       int a1[]={1,2,3,4,5};
       int a2[]={5,6,7,8,9};
       
       Set<Integer> set = new HashSet<>();
       for(int i=0;i<a1.length;i++)
       {
           set.add(a1[i]);
       }
       for(int i=0;i<a2.length;i++)
       {
           if(set.contains(a2[i]))
           {
               System.out.println(a2[i]);
           }
          
       }
       
       
   }
        
    }
    
