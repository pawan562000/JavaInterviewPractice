package com.practice.streams;

public class Employee
{
    private int id;
    private String name;
    private long salary;
    
    
    Employee(int id,String name,long salary)
    {
        this.id=id;
        this.name=name;
        this.salary=salary;
    }
    
    public void setId(int id)
    {
        this.id=id;
    }
    public int getId()
    {
        return id;
    }
    
     public void setName(String name)
    {
        this.name=name;
    }
    public String getName()
    {
        return name;
    }
    
     public void setSalary(long salary)
    {
        this.salary=salary;
    }
    public long getSalary()
    {
        return salary;
    }
    
    public String toString()
    {
        return "["+id +", "+ name +", " +salary+"]";
    }
}

