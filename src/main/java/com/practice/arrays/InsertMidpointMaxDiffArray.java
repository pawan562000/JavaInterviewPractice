package com.practice.arrays;

import java.util.*;
public class InsertMidpointMaxDiffArray {
    public static void main(String args[]) {
        
        int arr[]={1,3,5,2,10};
        int narr[]= new int[arr.length+1];
        int max=0;
        int index=0;
        int element=0;
        for(int i=1;i<arr.length;i++)
        {
            if(Math.abs(arr[i-1]-arr[i])>max)
            {
                max=arr[i-1]-arr[i];
               // System.out.println(i);
                index=i;
               // System.out.println(index);
                element=(arr[i-1]+arr[i])/2;
            }
        }
        System.out.println(element);
        
        for(int i=0;i<=arr.length;i++)
        {
            if(i<index)
            {
                 narr[i]=arr[i];
            }
            else if(i==index)
            {
                narr[i]=element;
            }
            else
            {
                narr[i]=arr[i-1];
            }
        }
        
        int sum=0;
        for(int i=1;i<narr.length;i++)
        {
         sum+=Math.abs((narr[i-1]-narr[i])*(narr[i-1]-narr[i]));   
        }
        
        System.out.println(Arrays.toString(narr));
        System.out.println(sum);
        
        Arrays.sort(arr);
     
        int nsum=0;
         for(int i=1;i<arr.length;i++)
        {
         if(arr[0]==arr[arr.length-1])
        {
           nsum=0;
        }
        }
        
                System.out.println(nsum);
    }
}