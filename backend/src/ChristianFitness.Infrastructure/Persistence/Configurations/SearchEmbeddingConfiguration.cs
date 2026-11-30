using ChristianFitness.Domain.Search;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.ChangeTracking;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using Pgvector;

namespace ChristianFitness.Infrastructure.Persistence.Configurations;

/// <summary>
/// One row per searchable item (ADR 0127), keyed by kind and item. The embedding is pgvector's
/// <c>vector(1536)</c>, the dimensions of text-embedding-3-small; the migration adds its HNSW index on
/// cosine distance. The row is only written and ranked in SQL, never read back as a whole.
/// </summary>
internal sealed class SearchEmbeddingConfiguration : IEntityTypeConfiguration<SearchEmbedding>
{
    /// <summary>The dimensions of the deployed model; changing it needs every embedding made again.</summary>
    public const int Dimensions = 1536;

    public void Configure(EntityTypeBuilder<SearchEmbedding> builder)
    {
        builder.ToTable("SearchEmbeddings");
        builder.HasKey(e => new { e.Kind, e.ItemId });
        builder.Property(e => e.Kind).HasConversion<string>().HasMaxLength(16);
        builder.Property(e => e.TextHash).HasMaxLength(64);
        builder.Property(e => e.Embedding)
            .HasConversion(v => new Vector(v), v => v.ToArray())
            .HasColumnType($"vector({Dimensions})")
            .Metadata.SetValueComparer(new ValueComparer<float[]>(
                (a, b) => a != null && b != null && a.SequenceEqual(b),
                v => v.Length,
                v => v.ToArray()));
        // Approximate nearest neighbours by cosine distance, which search ranks by (ADR 0127).
        builder.HasIndex(e => e.Embedding).HasMethod("hnsw").HasOperators("vector_cosine_ops");
    }
}
